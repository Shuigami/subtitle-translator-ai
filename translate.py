from __future__ import annotations

from importlib import import_module
from functools import lru_cache


def _normalize_language_code(language: str) -> str:
	code = language.strip().lower()
	if not code:
		raise ValueError("Language code must not be empty.")
	return code


import torch


@lru_cache(maxsize=32)
def _load_marian_model(model_name: str):
	"""Load and cache Marian tokenizer/model to avoid re-downloading each call."""
	try:
		transformers = import_module("transformers")
	except ModuleNotFoundError as exc:
		raise ModuleNotFoundError(
			"Transformers is not installed. Install with: pip install transformers sentencepiece torch"
		) from exc

	device = "cuda" if torch.cuda.is_available() else "cpu"
	print(f"Loading translation model: {model_name} on {device}")
	
	try:
		tokenizer = transformers.MarianTokenizer.from_pretrained(model_name)
		model = transformers.MarianMTModel.from_pretrained(model_name).to(device)
		return tokenizer, model, device
	except Exception as e:
		print(f"Error loading model {model_name}: {e}")
		return None, None, device


_OPUS_MT_REPO_LANG: dict[str, str] = {
	"ja": "jap",
	"jp": "jap",
}

_OPUS_MT_PAIR_MODEL: dict[tuple[str, str], str] = {
	("en", "ko"): "Helsinki-NLP/opus-mt-tc-big-en-ko",
}


def _opus_mt_repo_lang(code: str) -> str:
	return _OPUS_MT_REPO_LANG.get(code, code)


def _opus_mt_model_id(source_code: str, target_code: str) -> str:
	src = _opus_mt_repo_lang(source_code)
	tgt = _opus_mt_repo_lang(target_code)
	pair = (src, tgt)
	if pair in _OPUS_MT_PAIR_MODEL:
		return _OPUS_MT_PAIR_MODEL[pair]
	return f"Helsinki-NLP/opus-mt-{src}-{tgt}"


def _try_translate_texts_marian(
	texts: list[str], model_name: str, batch_size: int
) -> list[str] | None:
	"""Translate with Marian; return None if the model could not be loaded."""
	tokenizer, model, device = _load_marian_model(model_name)
	if tokenizer is None or model is None:
		return None

	translated: list[str] = []
	for index in range(0, len(texts), batch_size):
		batch = texts[index : index + batch_size]
		encoded = tokenizer(
			batch,
			return_tensors="pt",
			padding=True,
			truncation=True,
		).to(device)

		generated = model.generate(
			**encoded,
			repetition_penalty=2.0,
			no_repeat_ngram_size=5,
		)
		translated.extend(tokenizer.batch_decode(generated, skip_special_tokens=True))

	return translated


def _translate_texts_marian(texts: list[str], model_name: str, batch_size: int) -> list[str]:
	result = _try_translate_texts_marian(texts, model_name, batch_size)
	if result is None:
		print(f"Warning: Could not load model {model_name}. Returning original texts.")
		return texts
	return result


_PIVOT_LANG = "en"


def _translate_texts_opus_auto_pivot(
	texts: list[str], source_code: str, target_code: str, batch_size: int
) -> list[str]:
	"""Use opus-mt direct pair when available; otherwise translate via English."""
	if source_code == target_code:
		return texts

	if source_code == _PIVOT_LANG:
		out = _try_translate_texts_marian(
			texts, _opus_mt_model_id(_PIVOT_LANG, target_code), batch_size
		)
		if out is not None:
			return out
		print(
			f"Warning: no working model for {_PIVOT_LANG}->{target_code}. Returning original texts."
		)
		return texts

	if target_code == _PIVOT_LANG:
		out = _try_translate_texts_marian(
			texts, _opus_mt_model_id(source_code, _PIVOT_LANG), batch_size
		)
		if out is not None:
			return out
		print(
			f"Warning: no working model for {source_code}->{_PIVOT_LANG}. Returning original texts."
		)
		return texts

	direct_id = _opus_mt_model_id(source_code, target_code)
	direct = _try_translate_texts_marian(texts, direct_id, batch_size)
	if direct is not None:
		return direct

	print(f"No direct model {direct_id}; chaining via {_PIVOT_LANG}.")
	step1 = _try_translate_texts_marian(
		texts, _opus_mt_model_id(source_code, _PIVOT_LANG), batch_size
	)
	if step1 is None:
		print(
			f"Warning: could not load {_opus_mt_model_id(source_code, _PIVOT_LANG)}. Returning original texts."
		)
		return texts

	step2 = _try_translate_texts_marian(
		step1, _opus_mt_model_id(_PIVOT_LANG, target_code), batch_size
	)
	if step2 is None:
		print(
			f"Warning: could not load {_opus_mt_model_id(_PIVOT_LANG, target_code)}. Returning original texts."
		)
		return texts
	return step2


def translate_segments(
	transcription: dict[str, str | list[dict[str, float | str]]],
	target_language: str,
	*,
	batch_size: int = 8,
	model_name: str | None = None,
) -> list[dict[str, float | str]]:
	"""Translate Whisper-like subtitle segments using MarianMT.

	Expected input segment format:
		{"start": 0.0, "end": 1.2, "text": "Bonjour"}

	Args:
		segments: Iterable of subtitle segments.
		target_language: Destination language code (for example "en", "es", "fr", "ja", "ko", "zh").
		batch_size: Number of subtitle lines translated at once.
		model_name: Optional custom Marian model name (single model only).
			By default uses Helsinki-NLP/opus-mt-<source>-<target> when it exists;
			otherwise translates via English (source->en->target).

	Returns:
		A new list of segments with translated "text" while preserving
		"start" and "end" values.

	Raises:
		ModuleNotFoundError: If Transformers dependencies are not installed.
		ValueError: If language or batch arguments are invalid.
	"""

	if batch_size <= 0:
		raise ValueError("batch_size must be greater than 0.")

	segments = transcription.get("segments")

	source_code = _normalize_language_code(str(transcription.get("language") or "en"))
	target_code = _normalize_language_code(target_language)

	if source_code == "auto":
		raise ValueError(
			"MarianMT does not support source_language='auto'. Provide an explicit code like 'fr'."
		)

	cleaned_segments: list[dict[str, float | str]] = []
	texts_to_translate: list[str] = []
	segment_indexes_to_translate: list[int] = []

	for segment in segments:
		text = str(segment.get("text", "")).strip()

		cleaned_segment = {
			"start": float(segment.get("start", 0.0)),
			"end": float(segment.get("end", 0.0)),
			"text": text,
		}
		cleaned_segments.append(cleaned_segment)

		if text:
			segment_indexes_to_translate.append(len(cleaned_segments) - 1)
			texts_to_translate.append(text)

	if not texts_to_translate:
		return cleaned_segments

	if model_name:
		translated_texts = _translate_texts_marian(
			texts_to_translate,
			model_name=model_name,
			batch_size=batch_size,
		)
	else:
		translated_texts = _translate_texts_opus_auto_pivot(
			texts_to_translate,
			source_code,
			target_code,
			batch_size,
		)

	# translated_segments = [segment.copy() for segment in cleaned_segments]
	# for index, translated_text in zip(segment_indexes_to_translate, translated_texts, strict=True):
	# 	translated_segments[index]["text"] = str(translated_text)
	translated_segments = [segment.copy() for segment in cleaned_segments]
	for index, translated_text in zip(segment_indexes_to_translate, translated_texts, strict=True):
		translated_segments[index]["original_text"] = translated_segments[index]["text"]
		translated_segments[index]["text"] = str(translated_text)

	return translated_segments


if __name__ == "__main__":
	# sample_segments = [{'start': 0.0, 'end': 4.2, 'text': "Bon voilà je peux vous le dire maintenant j'ai acheté une cafetière voilà"}, {'start': 4.2, 'end': 9.4, 'text': "pas parce que j'aime bien le café non pas du tout non non non c'est pour me l'appréter"}, {'start': 9.4, 'end': 13.1, 'text': "en fait aujourd'hui les gens quand ils pensent au café c'est"}, {'start': 13.1, 'end': 23.7, 'text': "alors qu'en vrai c'est"}, {'start': 23.7, 'end': 28.5, 'text': "quoi d'aile ?"}, {'start': 28.5, 'end': 34.4, 'text': 'on est à nous finit boucan ?'}, {'start': 34.4, 'end': 38.8, 'text': "non c'est un génieux d'avoir mis un mart au piqueur dans une cafetière, bonne idée"}, {'start': 38.8, 'end': 42.0, 'text': "très intelligent en plus j'étais obligé de m'acheter une cafetière"}, {'start': 42.0, 'end': 45.2, 'text': "j'étais obligé pour avoir la classe, tu peux pas avoir la classe avec du café"}, {'start': 45.2, 'end': 48.5, 'text': "soluble par exemple, pas possible, tu fais un café ? oui s'il te plait"}, {'start': 48.5, 'end': 51.1, 'text': "mets de l'eau chaude, tu te démerdes ?"}, {'start': 51.1, 'end': 57.3, 'text': 'connard non non non pour avoir la classe en fait il faut'}, {'start': 57.3, 'end': 59.7, 'text': 'avoir absolument la cafetière avec les capsules'}, {'start': 59.7, 'end': 64.1, 'text': 'il y a une vingtaine de capsules de toutes les couleurs avec des noms que tu ne'}, {'start': 64.2, 'end': 68.8, 'text': "retiens pas, livanto, enfin c'est une capsule marron"}, {'start': 68.8, 'end': 73.0, 'text': 'et qui ont plus ou moins tout le même goût un moment faut se le dire'}, {'start': 73.0, 'end': 76.4, 'text': "il suffit de dire la description des goûts des capsules pour comprendre qu'on se fout"}, {'start': 76.4, 'end': 81.2, 'text': 'totalement de ta gueule, vivalto longo, complexe et équilibré'}, {'start': 81.2, 'end': 90.6, 'text': 'et ma capsule préférée, dulçao, do brasil, doux et moelleux'}, {'start': 90.6, 'end': 97.6, 'text': 'un café moelleux, on vous prend pour des cons et ça vous va'}, {'start': 97.6, 'end': 102.0, 'text': "un café moelleux, pas de problème ok, café moelleux c'est parti"}, {'start': 102.0, 'end': 105.5, 'text': 'qui veut un café, tu veux un café moelleux, café moelleux pour tout le monde'}, {'start': 105.5, 'end': 110.4, 'text': "alors la technique pour paraître connaisseur en café c'est de faire semblant"}, {'start': 110.4, 'end': 115.1, 'text': 'en fait, tu fais genre, je le reconnais il est complexe et tout'}, {'start': 115.1, 'end': 118.7, 'text': "le problème c'est que ça dure pas très longtemps avec le général"}, {'start': 119.1, 'end': 121.1, 'text': 'tiens, ton dulçao de brasil, merci'}, {'start': 125.1, 'end': 127.7, 'text': "doux et moelleux, vraiment comme je l'aime"}, {'start': 127.7, 'end': 129.7, 'text': "en fait je t'ai fait un vivalto longo"}, {'start': 134.0, 'end': 136.0, 'text': 'oui oui oui oui'}, {'start': 136.0, 'end': 139.0, 'text': "on reconnait tout le temps pour moi c'est le côté complexe"}, {'start': 139.0, 'end': 142.0, 'text': "j'éconne, c'est bien un dulçao de brasil"}, {'start': 144.0, 'end': 147.0, 'text': "voilà c'est ce que j'avais dit au début"}, {'start': 147.0, 'end': 149.0, 'text': "non en fait c'est du coca"}, {'start': 152.0, 'end': 154.0, 'text': 'ah oui, il y a des bulles'}, {'start': 154.0, 'end': 158.0, 'text': 'alors le petit truc à savoir pour faire le connaisseur en café'}, {'start': 158.0, 'end': 160.0, 'text': "ça va être toujours, c'est extrêmement simple"}, {'start': 160.0, 'end': 162.0, 'text': 'tiens ton café, merci'}, {'start': 162.0, 'end': 163.0, 'text': 'combien de sucre ?'}, {'start': 163.0, 'end': 165.0, 'text': "le mec qui s'y connait en café, vraiment"}, {'start': 165.0, 'end': 167.0, 'text': 'le bois sans sucre'}, {'start': 167.0, 'end': 170.0, 'text': 'ah non non moi je le bois sans sucre en fait'}, {'start': 172.0, 'end': 175.0, 'text': "c'est amère, c'est dégueu, c'est amère, je veux vomir, il me faut du sucre"}, {'start': 175.0, 'end': 177.0, 'text': "c'est amère, c'est dégueulasse, je veux vomir, c'est amère, c'est dégueulasse"}, {'start': 177.0, 'end': 179.0, 'text': "c'est tellement bon"}, {'start': 182.0, 'end': 184.0, 'text': "c'est amère, c'est amère, c'est dégueu"}, {'start': 184.0, 'end': 187.0, 'text': 'vous pouvez retrouver toutes mes autres vidéos sur Cyprien.fr'}, {'start': 187.0, 'end': 191.0, 'text': "d'ailleurs vous pouvez partager ma vidéo sur facebook si vous voulez"}, {'start': 191.0, 'end': 193.0, 'text': 'et si tu rejoint ma page'}, {'start': 193.0, 'end': 196.0, 'text': 'je teoffre un café'}, {'start': 196.0, 'end': 198.0, 'text': 'je suis comme ça'}, {'start': 198.0, 'end': 200.0, 'text': 'on va là'}, {'start': 201.0, 'end': 203.0, 'text': "c'est amère"}, {'start': 204.0, 'end': 206.0, 'text': 'dégueulasse'}]
	# sample_segments = [{'start': 0.0, 'end': 11.0, 'text': 'Le Corbeau et le Renard'}, {'start': 11.0, 'end': 18.0, 'text': 'Maître Corbeau sur un arbre perché,'}, {'start': 18.0, 'end': 21.0, 'text': 'Tenu dans son bec un fromage.'}, {'start': 21.0, 'end': 26.0, 'text': "Maître Renard par l'odeur à l'aîcher,"}, {'start': 26.0, 'end': 29.0, 'text': 'Luitain à peu près ce langage.'}, {'start': 29.0, 'end': 34.0, 'text': 'Bonjour Monsieur du Corbeau.'}, {'start': 34.0, 'end': 38.0, 'text': 'Que vous êtes jolis,'}, {'start': 38.0, 'end': 41.0, 'text': 'Que vous me semblez beau,'}, {'start': 41.0, 'end': 43.0, 'text': 'Sans mentir,'}, {'start': 43.0, 'end': 48.0, 'text': 'Si votre ramage se rapporte à votre plumage,'}, {'start': 48.0, 'end': 53.0, 'text': 'Vous êtes le phénix des hôtes de ses bois.'}, {'start': 53.0, 'end': 58.0, 'text': 'A ses mots, le Corbeau ne se sent pas de joie,'}, {'start': 58.0, 'end': 61.0, 'text': 'Et pour montrer sa belle voix,'}, {'start': 61.0, 'end': 64.0, 'text': 'Il ouvre un large bec,'}, {'start': 64.0, 'end': 66.0, 'text': 'Laisse tomber sa proie.'}, {'start': 66.0, 'end': 70.0, 'text': "Le Renard s'en saisit et dit,"}, {'start': 70.0, 'end': 73.0, 'text': 'Mon bon monsieur,'}, {'start': 73.0, 'end': 76.0, 'text': 'Apprenez que tout flatteur'}, {'start': 76.0, 'end': 80.0, 'text': "Vite aux dépens de celui qu'il écoute."}, {'start': 80.0, 'end': 85.0, 'text': 'Cette leçon vaut bien un fromage sans doute.'}, {'start': 85.0, 'end': 91.0, 'text': 'Le Corbeau honteux et confus,'}, {'start': 91.0, 'end': 96.0, 'text': "Jura mes un peu tard qu'on ne lui prendrait plus."}, {'start': 110.0, 'end': 115.0, 'text': "Sous-titres réalisés par la communauté d'Amara.org"}]
	transcription = {
		'language': 'fr',
		'segments': [{'start': 0.0, 'end': 11.0, 'text': 'Le Corbeau et le Renard', 'original_text': 'Le Corbeau et le Renard'}, {'start': 11.0, 'end': 18.0, 'text': 'Maître Corbeau sur un arbre perché,', 'original_text': 'Maître Corbeau sur un arbre perché,'}, {'start': 18.0, 'end': 21.0, 'text': 'Tenu dans son bec un fromage.', 'original_text': 'Tenu dans son bec un fromage.'}, {'start': 21.0, 'end': 26.0, 'text': "Maître Renard par l'odeur à l'aîcher,", 'original_text': "Maître Renard par l'odeur à l'aîcher,"}, {'start': 26.0, 'end': 29.0, 'text': 'Luitain à peu près ce langage.', 'original_text': 'Luitain à peu près ce langage.'}, {'start': 29.0, 'end': 34.0, 'text': 'Bonjour Monsieur du Corbeau.', 'original_text': 'Bonjour Monsieur du Corbeau.'}, {'start': 34.0, 'end': 38.0, 'text': 'Que vous êtes jolis,', 'original_text': 'Que vous êtes jolis,'}, {'start': 38.0, 'end': 41.0, 'text': 'Que vous me semblez beau,', 'original_text': 'Que vous me semblez beau,'}, {'start': 41.0, 'end': 43.0, 'text': 'Sans mentir,', 'original_text': 'Sans mentir,'}, {'start': 43.0, 'end': 48.0, 'text': 'Si votre ramage se rapporte à votre plumage,', 'original_text': 'Si votre ramage se rapporte à votre plumage,'}, {'start': 48.0, 'end': 53.0, 'text': 'Vous êtes le phénix des hôtes de ses bois.', 'original_text': 'Vous êtes le phénix des hôtes de ses bois.'}, {'start': 53.0, 'end': 58.0, 'text': 'A ses mots, le Corbeau ne se sent pas de joie,', 'original_text': 'A ses mots, le Corbeau ne se sent pas de joie,'}, {'start': 58.0, 'end': 61.0, 'text': 'Et pour montrer sa belle voix,', 'original_text': 'Et pour montrer sa belle voix,'}, {'start': 61.0, 'end': 64.0, 'text': 'Il ouvre un large bec,', 'original_text': 'Il ouvre un large bec,'}, {'start': 64.0, 'end': 66.0, 'text': 'Laisse tomber sa proie.', 'original_text': 'Laisse tomber sa proie.'}, {'start': 66.0, 'end': 70.0, 'text': "Le Renard s'en saisit et dit,", 'original_text': "Le Renard s'en saisit et dit,"}, {'start': 70.0, 'end': 73.0, 'text': 'Mon bon monsieur,', 'original_text': 'Mon bon monsieur,'}, {'start': 73.0, 'end': 76.0, 'text': 'Apprenez que tout flatteur', 'original_text': 'Apprenez que tout flatteur'}, {'start': 76.0, 'end': 80.0, 'text': "Vite aux dépens de celui qu'il écoute.", 'original_text': "Vite aux dépens de celui qu'il écoute."}, {'start': 80.0, 'end': 85.0, 'text': 'Cette leçon vaut bien un fromage sans doute.', 'original_text': 'Cette leçon vaut bien un fromage sans doute.'}, {'start': 85.0, 'end': 91.0, 'text': 'Le Corbeau honteux et confus,', 'original_text': 'Le Corbeau honteux et confus,'}, {'start': 91.0, 'end': 96.0, 'text': "Jura mes un peu tard qu'on ne lui prendrait plus.", 'original_text': "Jura mes un peu tard qu'on ne lui prendrait plus."}, {'start': 110.0, 'end': 115.0, 'text': "Sous-titres réalisés par la communauté d'Amara.org", 'original_text': "Sous-titres réalisés par la communauté d'Amara.org"}]
	}

	print(
		translate_segments(
			transcription,
			target_language="es",
		)
	)

// Éléments DOM 
const pageUpload = document.getElementById('page-upload');
const pageProcessing = document.getElementById('page-processing');
const pageResult = document.getElementById('page-result');

const uploadZone = document.getElementById('upload-zone');
const fileInput = document.getElementById('myfile');
const launchBtn = document.getElementById('launch-btn');

const processingMsg = document.getElementById('processing-msg');
const progressBar = document.getElementById('progress-bar');
const progressPct = document.getElementById('progress-pct');

// Navigation
function afficherPage(nom) {
    pageUpload.style.display = 'none';
    pageProcessing.style.display = 'none';
    pageResult.style.display = 'none';

    if (nom === 'upload') pageUpload.style.display = 'block';
    if (nom === 'processing') pageProcessing.style.display = 'block';
    if (nom === 'result') pageResult.style.display = 'block';
}

function mettreAJourEtapes(etapeActive) {
    for (let i = 1; i <= 3; i++) {
        const etape = document.getElementById('step-' + i);
        etape.classList.remove('active', 'done');
        if (i < etapeActive) etape.classList.add('done');
        if (i === etapeActive) etape.classList.add('active');
    }
}

// Au démarrage, on affiche seulement la page upload
afficherPage('upload');
mettreAJourEtapes(1);

// Upload 
let fichierSelectionne = null;

uploadZone.addEventListener('click', function() {
    fileInput.click();
});

uploadZone.addEventListener('dragover', function(e) {
    e.preventDefault();
    uploadZone.style.borderColor = '#7C3AED';
    uploadZone.style.background = '#EDE9FE';
});

uploadZone.addEventListener('dragleave', function() {
    uploadZone.style.borderColor = '';
    uploadZone.style.background = '';
});

uploadZone.addEventListener('drop', function(e) {
    e.preventDefault();
    uploadZone.style.borderColor = '';
    uploadZone.style.background = '';
    const fichier = e.dataTransfer.files[0];
    if (fichier && fichier.type.startsWith('video/')) {
        fichierSelectionne = fichier;
        // console.log('Fichier déposé : ' + fichierSelectionne.name);
    }
});

async function appelAPI() {
    try {
        const formData = new FormData();
        formData.append('video', fichierSelectionne);
        formData.append('target_language', document.getElementById('langue-cible').value);

        processingMsg.textContent = 'Envoi de la vidéo au serveur...';

        const response = await fetch('http://localhost:8000/process-video', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error('Erreur serveur : ' + response.status);
        }

        const data = await response.json();
        console.log(data);
        segments.length = 0;
        // data.segments.forEach(function(seg) {
        //     segments.push(seg);
        // });
        // data.segments.forEach(function(seg) {
        //     segments.push({
        //         start: seg.start,
        //         end: seg.end,
        //         original: seg.text,
        //         translated: seg.text
        //     });
        // });
        data.segments.forEach(function(seg) {
            segments.push({
                start: seg.start,
                end: seg.end,
                original: seg.original_text,
                translated: seg.text
            });
        });

        afficherResultat();

    } catch (erreur) {
        console.error(erreur);
        processingMsg.textContent = 'Erreur — vérifier que le serveur tourne.';
    }
}

launchBtn.addEventListener('click', async function() {
    afficherPage('processing');
    mettreAJourEtapes(2);
    if (fichierSelectionne) {
        await appelAPI();
    } else {
        simulerTraitement();
    }
});


// Données de démonstration
const segments = [
    { start: 0.0,  end: 4.8,  original: "Bonjour à tous et bienvenue.", translated: "Hello everyone and welcome." },
    { start: 5.0,  end: 9.2,  original: "Aujourd'hui on parle d'IA.", translated: "Today we talk about AI." },
    { start: 9.5,  end: 13.8, original: "Voici nos dernières recherches.", translated: "Here is our latest research." },
    { start: 14.0, end: 18.5, original: "Commençons par un aperçu général.", translated: "Let's start with an overview." },
];

// Simulation
const etapesSim = [
    { pct: 20,  msg: 'Extraction audio...' },
    { pct: 45,  msg: 'Transcription avec Whisper...' },
    { pct: 70,  msg: 'Traduction des segments...' },
    { pct: 90,  msg: 'Génération des sous-titres...' },
    { pct: 100, msg: 'Finalisation...' },
];

function simulerTraitement() {
    let idx = 0;
    function prochaine() {
        if (idx >= etapesSim.length) {
            afficherResultat();
            return;
        }
        const etape = etapesSim[idx];
        processingMsg.textContent = etape.msg;
        progressBar.style.width = etape.pct + '%';
        progressPct.textContent = etape.pct + '%';
        idx++;
        setTimeout(prochaine, 1000);
    }
    prochaine();
}

// Affichage résultat
function afficherResultat() {
    afficherPage('result');
    mettreAJourEtapes(3);
    afficherSegments();
    // Charger la vidéo si disponible
    if (fichierSelectionne) {
        videoPlayer.src = URL.createObjectURL(fichierSelectionne);
    }
}

// Segments
const segmentsList = document.getElementById('segments-list');

function afficherSegments() {
    segmentsList.innerHTML = '';
    segments.forEach(function(seg) {
        const div = document.createElement('div');
        div.className = 'segment';

        let contenu = '';
        if (ongletActif === 'bilingue') {
            contenu = `<p class="seg-orig">${seg.original}</p>
                       <p class="seg-trans">${seg.translated}</p>`;
        } else if (ongletActif === 'original') {
            contenu = `<p class="seg-orig">${seg.original}</p>`;
        } else if (ongletActif === 'traduit') {
            contenu = `<p class="seg-trans">${seg.translated}</p>`;
        }

        div.innerHTML = `
            <span class="seg-time">${formaterTemps(seg.start)}</span>
            <div class="seg-body">${contenu}</div>
        `;
        segmentsList.appendChild(div);
    });
}

// Utilitaires
function formaterTemps(secondes) {
    const m = Math.floor(secondes / 60);
    const s = Math.floor(secondes % 60);
    return m + ':' + (s < 10 ? '0' + s : s);
}

// Export .srt 
const exportBtn = document.getElementById('export-srt-btn');

exportBtn.addEventListener('click', function() {
    let contenu = '';
    segments.forEach(function(seg, idx) {
        contenu += (idx + 1) + '\n';
        contenu += toSRTTemps(seg.start) + ' --> ' + toSRTTemps(seg.end) + '\n';
        contenu += seg.original + '\n';
        contenu += seg.translated + '\n\n';
    });

    const blob = new Blob([contenu], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'sous-titres.srt';
    a.click();
    URL.revokeObjectURL(url);
});

function toSRTTemps(secondes) {
    const h  = Math.floor(secondes / 3600);
    const m  = Math.floor((secondes % 3600) / 60);
    const s  = Math.floor(secondes % 60);
    const ms = Math.round((secondes % 1) * 1000);
    return pad(h) + ':' + pad(m) + ':' + pad(s) + ',' + pad(ms, 3);
}

function pad(n, taille = 2) {
    return String(n).padStart(taille, '0');
}

// Nouvelle vidéo
const newBtn = document.getElementById('new-btn');

newBtn.addEventListener('click', function() {
    fichierSelectionne = null;
    fileInput.value = '';
    progressBar.style.width = '0%';
    progressPct.textContent = '0%';
    document.getElementById('file-info').style.display = 'none';
    afficherPage('upload');
    mettreAJourEtapes(1);
});

// Onglets
const onglets = document.querySelectorAll('.tab');
let ongletActif = 'bilingue';

onglets.forEach(function(onglet) {
    onglet.addEventListener('click', function() {
        onglets.forEach(function(o) { o.classList.remove('active'); });
        onglet.classList.add('active');
        ongletActif = onglet.textContent.toLowerCase();
        afficherSegments();
    });
});

// Lecteur vidéo
const videoPlayer = document.getElementById('video-player');
const playPauseBtn = document.getElementById('play-pause-btn');
const seekFill = document.querySelector('.seek-fill');
const seekTrack = document.querySelector('.seek-track');
const timeCurrent = document.getElementById('time-current');
const timeTotal = document.getElementById('time-total');

playPauseBtn.addEventListener('click', function() {
    if (videoPlayer.paused) {
        videoPlayer.play();
        playPauseBtn.textContent = '⏸';
    } else {
        videoPlayer.pause();
        playPauseBtn.textContent = '▶';
    }
});

videoPlayer.addEventListener('timeupdate', function() {
    const pct = (videoPlayer.currentTime / videoPlayer.duration) * 100;
    seekFill.style.width = pct + '%';
    timeCurrent.textContent = formaterTemps(videoPlayer.currentTime);

    // Synchronisation des sous-titres
    const temps = videoPlayer.currentTime;
    const segActuel = segments.find(function(seg) {
        return temps >= seg.start && temps < seg.end;
    });

    if (segActuel) {
        document.getElementById('sub-orig').textContent = segActuel.original;
        document.getElementById('sub-trans').textContent = segActuel.translated;
    } else {
        document.getElementById('sub-orig').textContent = '';
        document.getElementById('sub-trans').textContent = '';
    }
});

videoPlayer.addEventListener('loadedmetadata', function() {
    timeTotal.textContent = formaterTemps(videoPlayer.duration);
});

seekTrack.addEventListener('click', function(e) {
    const rect = seekTrack.getBoundingClientRect();
    const pct = (e.clientX - rect.left) / rect.width;
    videoPlayer.currentTime = pct * videoPlayer.duration;
});

// détecte le fichier
// fileInput.addEventListener('change', function() {
//     if (fileInput.files[0]) {
//         fichierSelectionne = fileInput.files[0];
//         document.getElementById('file-name').textContent = '🎬 ' + fichierSelectionne.name;
//         document.getElementById('file-info').style.display = 'block';
//     }
// });
fileInput.addEventListener('change', function() {
    if (fileInput.files[0]) {
        fichierSelectionne = fileInput.files[0];
        const fileNameEl = document.getElementById('file-name');
        const fileInfoEl = document.getElementById('file-info');
        console.log('file-name:', fileNameEl);
        console.log('file-info:', fileInfoEl);
        if (fileNameEl) fileNameEl.textContent = '🎬 ' + fichierSelectionne.name;
        if (fileInfoEl) fileInfoEl.style.display = 'block';
    }
});
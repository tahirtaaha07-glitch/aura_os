/**
 * AURA AR - ENGINE SCRIPT
 */

const videoElement = document.querySelector('.input_video');
const mainCanvas = document.getElementById('mainCanvas');
const ctx = mainCanvas.getContext('2d');

let width, height;
let currentHands = [];
let particles = [];
let ripples = [];
let currentTheme = 'Rainbow';
let time = 0;
let lastTime = performance.now();

// Theme Definitions
const themes = {
    'Rainbow': (t, i) => `hsl(${(t * 50 + i * 30) % 360}, 100%, 60%)`,
    'Cyberpunk': (i) => i % 2 === 0 ? '#ff003c' : '#00f0ff',
    'Lava': (t) => `hsl(${(10 + Math.sin(t) * 10)}, 100%, 50%)`,
    'Ocean': (t, i) => `hsl(${190 + Math.sin(t + i) * 20}, 80%, 60%)`
};

function resize() {
    width = window.innerWidth;
    height = window.innerHeight;
    mainCanvas.width = width;
    mainCanvas.height = height;
}

window.addEventListener('resize', resize);
resize();

// Particle Physics
function createParticles(x, y, color) {
    for(let i=0; i<2; i++) {
        particles.push({
            x, y, 
            vx: (Math.random()-0.5)*8, 
            vy: (Math.random()-0.5)*8, 
            life: 1.0, 
            color 
        });
    }
}

function createShockwave(x, y, color) {
    ripples.push({ x, y, r: 0, life: 1.0, color });
}

function updatePhysics() {
    for(let i=particles.length-1; i>=0; i--) {
        let p = particles[i];
        p.x += p.vx; p.y += p.vy; p.life -= 0.02;
        if(p.life <= 0) particles.splice(i, 1);
        else {
            ctx.globalAlpha = p.life;
            ctx.fillStyle = p.color;
            ctx.beginPath(); ctx.arc(p.x, p.y, 3, 0, Math.PI*2); ctx.fill();
        }
    }
    for(let i=ripples.length-1; i>=0; i--) {
        let r = ripples[i];
        r.r += 8; r.life -= 0.03;
        if(r.life <= 0) ripples.splice(i, 1);
        else {
            ctx.strokeStyle = r.color; ctx.lineWidth = 3; ctx.globalAlpha = r.life;
            ctx.beginPath(); ctx.arc(r.x, r.y, r.r, 0, Math.PI*2); ctx.stroke();
        }
    }
    ctx.globalAlpha = 1;
}

function render(timestamp) {
    const dt = (timestamp - lastTime) / 1000;
    lastTime = timestamp;
    time += dt;

    ctx.clearRect(0, 0, width, height);
    ctx.globalCompositeOperation = 'screen';
    updatePhysics();

    if (currentHands.length > 0) {
        currentHands.forEach((hand, hIdx) => {
            const color = themes[currentTheme](time, hIdx);
            
            // Draw Interactive Points
            hand.forEach((lm, i) => {
                const px = lm.x * width;
                const py = lm.y * height;
                if ([4, 8, 12, 16, 20].includes(i)) {
                    ctx.shadowBlur = 10;
                    ctx.shadowColor = color;
                    ctx.fillStyle = "#fff";
                    ctx.beginPath(); ctx.arc(px, py, 5, 0, Math.PI*2); ctx.fill();
                    createParticles(px, py, color);
                }
            });

            // Pinch Detection
            const dist = Math.hypot(hand[4].x - hand[8].x, hand[4].y - hand[8].y);
            if (dist < 0.05) {
                document.getElementById('ui-gesture').innerText = "PINCH";
                createShockwave(hand[8].x * width, hand[8].y * height, color);
            } else {
                document.getElementById('ui-gesture').innerText = "OPEN";
            }
        });
    }
    requestAnimationFrame(render);
}

function initMediaPipe() {
    const hands = new Hands({locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`});
    hands.setOptions({
        maxNumHands: 2,
        modelComplexity: 1,
        minDetectionConfidence: 0.6,
        minTrackingConfidence: 0.6
    });

    hands.onResults((results) => {
        currentHands = results.multiHandLandmarks || [];
        document.getElementById('ui-status').innerText = currentHands.length > 0 ? "TRACKING" : "SEARCHING";
    });

    const camera = new Camera(videoElement, {
        onFrame: async () => await hands.send({image: videoElement}),
        width: 1280, height: 720
    });
    camera.start();
}

// Start Listeners
document.getElementById('startBtn').addEventListener('click', () => {
    document.getElementById('startOverlay').classList.add('hidden');
    document.querySelectorAll('.hidden').forEach(el => el.classList.remove('hidden'));
    initMediaPipe();
    requestAnimationFrame(render);
});

// Theme Switcher
document.querySelectorAll('.theme-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
        document.querySelectorAll('.theme-btn').forEach(b => b.classList.remove('active'));
        e.target.classList.add('active');
        currentTheme = e.target.getAttribute('data-theme');
    });
});
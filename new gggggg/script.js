gsap.registerPlugin(ScrollTrigger);

// Helper for Nav
function scrollToScene(pos) {
    window.scrollTo({ top: pos, behavior: 'smooth' });
}

// 1. Scene Transitions (Fade in/out as you scroll)
const scenes = gsap.utils.toArray('.scene');
scenes.forEach((scene, i) => {
    gsap.set(scene, { opacity: i === 0 ? 1 : 0 });
    
    ScrollTrigger.create({
        trigger: ".scroll-container",
        start: `${i * 33}% top`,
        end: `${(i + 1) * 33}% top`,
        onEnter: () => gsap.to(scene, { opacity: 1, duration: 1 }),
        onLeave: () => gsap.to(scene, { opacity: 0, duration: 1 }),
        onEnterBack: () => gsap.to(scene, { opacity: 1, duration: 1 }),
        onLeaveBack: () => gsap.to(scene, { opacity: 0, duration: 1 }),
    });
});

// 2. Scene 1: Mountain Parallax Logic
gsap.to("#sun", {
    y: 100, scale: 1.5,
    scrollTrigger: { trigger: ".scroll-container", start: "top top", end: "33% top", scrub: true }
});

gsap.to("#layer-back", { x: -100, scrollTrigger: { scrub: true }});
gsap.to("#layer-mid", { x: 50, scrollTrigger: { scrub: true }});
gsap.to("#layer-front", { y: 50, scrollTrigger: { scrub: true }});

// 3. Scene 2: Endless Spider Rotation
gsap.to("#spider-hand", {
    rotation: 360 * 10, // Many rotations for endless feel
    scrollTrigger: {
        trigger: ".scroll-container",
        start: "33% top",
        end: "66% top",
        scrub: 1
    }
});

// 4. Scene 3: Birthday Zoom & Glow
gsap.fromTo(".birthday-content", 
    { scale: 0.5, opacity: 0 },
    {
        scale: 1, opacity: 1,
        scrollTrigger: {
            trigger: ".scroll-container",
            start: "66% top",
            end: "bottom bottom",
            scrub: true
        }
    }
);

import streamlit as st
import streamlit.components.v1 as components


def render_lightfall(height=420):
    html = """
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        * {
            box-sizing: border-box;
        }

        html, body {
            margin: 0;
            width: 100%;
            height: 100%;
            overflow: hidden;
            background: transparent;
        }

        canvas {
            display: block;
            width: 100%;
            height: 100%;
        }
    </style>
    </head>
    <body>
    <canvas id="lightfall"></canvas>

    <script>
    (() => {
        const canvas = document.getElementById("lightfall");
        const ctx = canvas.getContext("2d");
        const reducedMotion = window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches;

        let width = 0;
        let height = 0;
        let streaks = [];
        let animationFrame;

        const pointer = {
            x: -1000,
            y: -1000
        };

        function resize() {
            const rect = canvas.getBoundingClientRect();
            const ratio = Math.min(window.devicePixelRatio || 1, 2);

            width = rect.width;
            height = rect.height;

            canvas.width = width * ratio;
            canvas.height = height * ratio;

            ctx.setTransform(ratio, 0, 0, ratio, 0, 0);

            streaks = Array.from(
                { length: Math.max(35, Math.floor(width / 13)) },
                () => createStreak(true)
            );
        }

        function createStreak(randomY = false) {
            return {
                x: Math.random() * width,
                y: randomY ? Math.random() * height : -20,
                length: 15 + Math.random() * 65,
                speed: 0.45 + Math.random() * 1.2,
                drift: (Math.random() - 0.5) * 0.35,
                opacity: 0.10 + Math.random() * 0.35,
                thickness: 0.5 + Math.random() * 0.8
            };
        }

        function draw() {
            ctx.clearRect(0, 0, width, height);

            for (const streak of streaks) {
                const dx = streak.x - pointer.x;
                const dy = streak.y - pointer.y;
                const distance = Math.sqrt(dx * dx + dy * dy);

                let bend = 0;

                if (distance < 180) {
                    bend = (1 - distance / 180) * 22;
                }

                const curveX = streak.x + bend;
                const gradient = ctx.createLinearGradient(
                    curveX,
                    streak.y,
                    streak.x,
                    streak.y + streak.length
                );

                gradient.addColorStop(
                    0,
                    "rgba(220, 240, 255)"
                );

                gradient.addColorStop(
                    0.5,
                    `rgba(220, 240, 255, ${streak.opacity})`
                );

                gradient.addColorStop(
                    1,
                    "rgba(220, 240, 255, 0)"
                );

                ctx.beginPath();
ctx.strokeStyle = gradient;
ctx.lineWidth = streak.thickness;
ctx.shadowColor = "rgba(130, 200, 255, 0.85)";
ctx.shadowBlur = 9;
                ctx.moveTo(streak.x, streak.y);
                ctx.quadraticCurveTo(
                    curveX,
                    streak.y + streak.length / 2,
                    streak.x + streak.drift * 8,
                    streak.y + streak.length
                );
                ctx.stroke();
ctx.shadowBlur = 0;
                if (!reducedMotion) {
                    streak.y += streak.speed;
                    streak.x += streak.drift;
                }

                if (streak.y > height + streak.length) {
                    Object.assign(streak, createStreak());
                }
            }

            if (!reducedMotion) {
                animationFrame = requestAnimationFrame(draw);
            }
        }

        canvas.addEventListener("pointermove", (event) => {
            const rect = canvas.getBoundingClientRect();
            pointer.x = event.clientX - rect.left;
            pointer.y = event.clientY - rect.top;
        });

        canvas.addEventListener("pointerleave", () => {
            pointer.x = -1000;
            pointer.y = -1000;
        });

        window.addEventListener("resize", resize);

        resize();
        draw();
    })();
    </script>
    </body>
    </html>
    """

    components.html(
        html,
        height=height,
        scrolling=False
    )

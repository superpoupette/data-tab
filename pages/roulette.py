
import streamlit as st
import streamlit.components.v1 as components
import random
import json
import html

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Roue de la productivité",
    page_icon="🎯",
    layout="wide"
)

# --------------------------------------------------
# STYLE
# --------------------------------------------------

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: #10131d;
        color: white;
    }

    h1 {
        text-align: center;
        font-weight: 800;
        color: white;
        padding-bottom: 5px;
    }

    .subtitle {
        text-align: center;
        color: #9299ac;
        margin-bottom: 35px;
    }

    .todo-container {
        background: #1b2030;
        border: 1px solid #2c3348;
        border-radius: 16px;
        padding: 22px;
    }

    .todo-title {
        font-size: 23px;
        font-weight: 700;
        margin-bottom: 15px;
    }

    .stTextInput input {
        background: #252c3e;
        color: white;
        border: 1px solid #414a63;
        border-radius: 10px;
    }

    .stButton button {
        border-radius: 10px;
        font-weight: 600;
    }

    div[data-testid="stCheckbox"] {
        padding: 5px 0;
    }

    .result-box {
        background: #222b40;
        border: 1px solid #53688f;
        border-radius: 14px;
        padding: 18px;
        text-align: center;
        margin-top: 20px;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "tasks" not in st.session_state:
    st.session_state.tasks = [
        {"name": "Faire du sport", "done": False},
        {"name": "Lire 20 minutes", "done": False},
        {"name": "Répondre aux mails", "done": False},
        {"name": "Ranger le bureau", "done": False},
        {"name": "Travailler sur un projet", "done": False},
        {"name": "Faire une pause", "done": False},
    ]

if "last_result" not in st.session_state:
    st.session_state.last_result = None

# --------------------------------------------------
# AJOUT DE TACHES
# --------------------------------------------------

def add_task():
    task = st.session_state.new_task.strip()

    if task:
        st.session_state.tasks.append({
            "name": task,
            "done": False
        })
        st.session_state.new_task = ""

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    "<h1>🎯 Roue de la productivité</h1>",
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Laisse le hasard décider de ta prochaine mission !</p>',
    unsafe_allow_html=True
)

# --------------------------------------------------
# LAYOUT
# --------------------------------------------------

left, right = st.columns([1.3, 0.9], gap="large")

# ==================================================
# GAUCHE : ROULETTE
# ==================================================

with left:

    st.markdown(
        '<div style="text-align:center; font-size:20px; '
        'font-weight:700; margin-bottom:15px;">'
        '🎡 Ta roulette</div>',
        unsafe_allow_html=True
    )

    active_tasks = [
        task["name"]
        for task in st.session_state.tasks
        if not task["done"]
    ]

    if active_tasks:

        # Préparation des données JavaScript
        tasks_json = json.dumps(active_tasks, ensure_ascii=False)

        # Roulette HTML / CSS / JavaScript
        roulette_html = """
        <!DOCTYPE html>
        <html>
        <head>
        <style>
            * {
                box-sizing: border-box;
            }

            body {
                margin: 0;
                padding: 10px 0;
                background: transparent;
                font-family: Arial, sans-serif;
                color: white;
            }

            .wheel-wrapper {
                width: 100%;
                display: flex;
                flex-direction: column;
                align-items: center;
            }

            .wheel-container {
                position: relative;
                width: min(440px, 90vw);
                aspect-ratio: 1;
            }

            canvas {
                width: 100%;
                height: 100%;
                border-radius: 50%;
                transition: transform 5s cubic-bezier(
                    0.12, 0.72, 0.08, 1
                );
                filter: drop-shadow(0 8px 18px rgba(0,0,0,0.4));
            }

            .pointer {
                position: absolute;
                top: -5px;
                left: 50%;
                transform: translateX(-50%);
                width: 0;
                height: 0;
                border-left: 17px solid transparent;
                border-right: 17px solid transparent;
                border-top: 34px solid #ffffff;
                z-index: 3;
                filter: drop-shadow(0 3px 4px rgba(0,0,0,0.5));
            }

            .center-button {
                position: absolute;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%);
                width: 86px;
                height: 86px;
                border-radius: 50%;
                background: linear-gradient(145deg, #ffffff, #dce3f2);
                color: #20283c;
                border: 6px solid #29334c;
                font-weight: 900;
                font-size: 13px;
                cursor: pointer;
                z-index: 4;
                box-shadow: 0 4px 15px rgba(0,0,0,0.4);
                transition: transform 0.2s;
            }

            .center-button:hover {
                transform: translate(-50%, -50%) scale(1.08);
            }

            .center-button:disabled {
                cursor: not-allowed;
                opacity: 0.7;
            }

            .result {
                width: 90%;
                max-width: 440px;
                text-align: center;
                margin-top: 25px;
                padding: 20px;
                background: #20283b;
                border: 1px solid #465574;
                border-radius: 14px;
                min-height: 85px;
            }

            .result-label {
                font-size: 12px;
                color: #aab4ca;
                text-transform: uppercase;
                letter-spacing: 2px;
                margin-bottom: 8px;
            }

            .result-value {
                font-size: 21px;
                font-weight: bold;
                color: #ffffff;
            }

            .info {
                color: #9da8be;
                font-size: 12px;
                margin-top: 15px;
            }
        </style>
        </head>

        <body>

        <div class="wheel-wrapper">

            <div class="wheel-container">
                <div class="pointer"></div>

                <canvas id="wheel" width="800" height="800">
                </canvas>

                <button class="center-button"
                    id="spinButton"
                    onclick="spinWheel()">
                    TOURNER
                </button>
            </div>

            <div class="result">
                <div class="result-label">
                    Ta prochaine mission
                </div>

                <div class="result-value" id="result">
                    Clique pour commencer !
                </div>
            </div>

            <div class="info" id="info"></div>

        </div>

        <script>
            const tasks = TASKS_PLACEHOLDER;

            const canvas = document.getElementById("wheel");
            const ctx = canvas.getContext("2d");

            const colors = [
                "#5865F2",
                "#9B59B6",
                "#E67E22",
                "#16A085",
                "#E84393",
                "#2980B9",
                "#D35400",
                "#27AE60",
                "#8E44AD",
                "#C0392B",
                "#2C82C9",
                "#F39C12"
            ];

            const center = 400;
            const radius = 390;
            const slice = (2 * Math.PI) / tasks.length;

            let rotation = 0;
            let spinning = false;

            function drawWheel() {

                ctx.clearRect(0, 0, 800, 800);

                tasks.forEach((task, i) => {

                    const start = -Math.PI / 2 + i * slice;
                    const end = start + slice;

                    ctx.beginPath();
                    ctx.moveTo(center, center);
                    ctx.arc(
                        center, center, radius,
                        start, end
                    );
                    ctx.closePath();

                    ctx.fillStyle = colors[i % colors.length];
                    ctx.fill();

                    ctx.strokeStyle = "#ffffff";
                    ctx.lineWidth = 5;
                    ctx.stroke();

                    // Texte des secteurs
                    ctx.save();

                    ctx.translate(center, center);
                    ctx.rotate(start + slice / 2);

                    ctx.textAlign = "right";
                    ctx.textBaseline = "middle";
                    ctx.fillStyle = "white";
                    ctx.font = "bold 23px Arial";

                    let text = task;

                    if (text.length > 23) {
                        text = text.substring(0, 21) + "...";
                    }

                    ctx.shadowColor = "rgba(0,0,0,0.4)";
                    ctx.shadowBlur = 4;

                    ctx.fillText(text, radius - 30, 0);

                    ctx.restore();

                });

                // Contour extérieur
                ctx.beginPath();
                ctx.arc(center, center, radius, 0, 2 * Math.PI);
                ctx.strokeStyle = "#ffffff";
                ctx.lineWidth = 10;
                ctx.stroke();
            }

            drawWheel();

            function spinWheel() {

                if (spinning || tasks.length === 0) return;

                spinning = true;

                const button = document.getElementById("spinButton");
                const result = document.getElementById("result");

                button.disabled = true;
                button.innerText = "⏳";
                result.innerText = "La roue tourne...";

                // Tirage aléatoire d'une tâche
                const winner = Math.floor(Math.random() * tasks.length);

                // Calcul de l'angle pour placer le secteur gagnant
                // sous le pointeur situé en haut.
                const centerAngle = -90 + (winner + 0.5) * (360 / tasks.length);

                const targetAngle = ((-90 - centerAngle) % 360 + 360) % 360;

                const currentAngle = rotation % 360;
                const extraAngle = (targetAngle - currentAngle + 360) % 360;

                // Plusieurs tours complets avant l'arrêt
                rotation += 360 * 6 + extraAngle;

                canvas.style.transform = "rotate(" + rotation + "deg)";

                setTimeout(() => {

                    result.innerText = "🎉 " + tasks[winner];

                    button.disabled = false;
                    button.innerText = "REJOUER";

                    spinning = false;

                }, 5100);
            }

            document.getElementById("info").innerText =
                tasks.length + " tâche(s) dans la roulette";

        </script>

        </body>
        </html>
        """

        roulette_html = roulette_html.replace(
            "TASKS_PLACEHOLDER",
            tasks_json
        )

        components.html(
            roulette_html,
            height=630,
            scrolling=False
        )

    else:

        st.markdown("""
        <div style="
            background:#20283b;
            border:1px solid #465574;
            border-radius:16px;
            padding:60px 20px;
            text-align:center;
        ">
            <div style="font-size:55px;">🎯</div>
            <h3>Aucune tâche disponible</h3>
            <p style="color:#9da8be;">
                Ajoute ou réactive une tâche pour relancer la roue.
            </p>
        </div>
        """, unsafe_allow_html=True)


# ==================================================
# DROITE : TO DO LIST
# ==================================================

with right:

    st.markdown("""
    <div class="todo-container">
        <div class="todo-title">📝 To do</div>
        <div style="color:#9da8be;font-size:13px;">
            Organise tes missions et laisse la roue choisir.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    # Ajouter une tâche
    with st.form("add_task_form", clear_on_submit=True):

        st.text_input(
            "Nouvelle tâche",
            placeholder="Ex : Préparer une présentation...",
            key="new_task"
        )

        st.form_submit_button(
            "＋ Ajouter une tâche",
            use_container_width=True,
            on_click=add_task
        )

    st.divider()

    # Statistiques
    total = len(st.session_state.tasks)
    completed = sum(
        1 for task in st.session_state.tasks if task["done"]
    )
    remaining = total - completed

    col1, col2 = st.columns(2)

    with col1:
        st.metric("À faire", remaining)

    with col2:
        st.metric("Terminées", completed)

    st.progress(
        completed / total if total > 0 else 0
    )

    st.divider()

    st.markdown("### 🔥 Tes tâches actives")

    active_tasks = [
        (i, task)
        for i, task in enumerate(st.session_state.tasks)
        if not task["done"]
    ]

    if not active_tasks:
        st.info("Toutes tes tâches sont terminées ! 🎉")

    for index, task in active_tasks:

        st.checkbox(
            task["name"],
            key=f"task_{index}",
            value=False,
            on_change=lambda i=index: st.session_state.tasks[i].update(
                {"done": True}
            )
        )

    # Les tâches terminées sont masquées mais conservées.
    if completed > 0:

        st.divider()

        with st.expander(
            f"✅ Tâches terminées ({completed})"
        ):

            for index, task in enumerate(st.session_state.tasks):

                if task["done"]:

                    st.markdown(
                        f"<div style='color:#9299ac;"
                        f"text-decoration:line-through;"
                        f"padding:6px 0;'>"
                        f"✓ {html.escape(task['name'])}"
                        f"</div>",
                        unsafe_allow_html=True
                    )

                    if st.button(
                        "↩ Réactiver",
                        key=f"restore_{index}"
                    ):
                        task["done"] = False
                        st.rerun()

    st.divider()

    if st.button(
        "🗑 Réinitialiser les tâches",
        use_container_width=True
    ):
        st.session_state.tasks = []
        st.rerun()

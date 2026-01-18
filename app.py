import streamlit as st
import random
import streamlit.components.v1 as components

# =========================
# CONFIGURAÇÃO DA PÁGINA
# =========================
st.set_page_config(
    page_title="Bingo",
    page_icon="🎱",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Esconde menu, header e footer para ficar bonito na TV
st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Fundo escuro para realçar o número */
body {
    background-color: #000000;
}

/* Container principal centralizado */
.big-container {
    display: flex;
    justify-content: center;
    align-items: center;
    margin-top: 1rem;
    margin-bottom: 1rem;
}

/* Estilo do quadrado com a letra e o número */
.big-number {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    border-radius: 30px;
    padding: 2rem 3rem;
    background: radial-gradient(circle at top, #66cc66, #99e699);
    box-shadow: 0 0 40px rgba(102, 204, 102, 0.4);
}

/* Letra B I N G O */
.big-number .letter {
    font-size: 9rem;   /* era 6rem */
    font-weight: 900;
    line-height: 1;
}

.big-number .number {
    font-size: 12rem;  /* era 7rem */
    font-weight: 900;
    line-height: 1;
}


/* Texto de apoio abaixo do número */
.big-label {
    text-align: center;
    margin-top: 0.5rem;
    font-size: 1.3rem;
}

/* Grade de números */
.number-grid {
    display: grid;
    grid-template-columns: repeat(15, 1fr);
    gap: 0.25rem;
    font-size: 0.9rem;
}

.number-cell {
    border-radius: 8px;
    padding: 0.3rem 0.1rem;
    text-align: center;
    border: 1px solid #444;
}

.number-cell.on {
    background-color: #22c55e; /* verde */
    color: white;
    font-weight: 700;
    border-color: #16a34a;
}

.number-cell.off {
    background-color: #111;
    color: #999;
}

.history-pill {
    display: inline-block;
    padding: 0.25rem 0.6rem;
    border-radius: 999px;
    margin: 0.1rem;
    background-color: #1f2933;
    color: #f9fafb;
    font-size: 0.9rem;
}
</style>
""", unsafe_allow_html=True)


# =========================
# FUNÇÕES AUXILIARES
# =========================
def fullscreen_button():
    """
    Renderiza um botão que alterna entre tela cheia e normal
    usando a Fullscreen API na JANELA PAI do Streamlit (não só no iframe).
    """
    components.html(
        """
        <div style="text-align: right; margin-bottom: 10px;">
            <button
                id="fs-btn"
                style="
                    padding: 8px 18px;
                    border-radius: 999px;
                    border: none;
                    font-size: 14px;
                    cursor: pointer;
                    background: #111827;
                    color: #f9fafb;
                "
            >
                🖥️ Tela cheia
            </button>
        </div>

        <script>
        const btn = document.getElementById("fs-btn");
        if (btn) {
            btn.onclick = () => {
                const win = window.parent || window;      // <-- pega a janela PAI
                const doc = win.document;
                const elem = doc.documentElement;

                const isFull = doc.fullscreenElement ||
                               doc.webkitFullscreenElement ||
                               doc.msFullscreenElement;

                if (!isFull) {
                    // ENTRAR em tela cheia
                    if (elem.requestFullscreen) {
                        elem.requestFullscreen();
                    } else if (elem.webkitRequestFullscreen) {
                        elem.webkitRequestFullscreen();
                    } else if (elem.msRequestFullscreen) {
                        elem.msRequestFullscreen();
                    }
                } else {
                    // SAIR de tela cheia
                    if (doc.exitFullscreen) {
                        doc.exitFullscreen();
                    } else if (doc.webkitExitFullscreen) {
                        doc.webkitExitFullscreen();
                    } else if (doc.msExitFullscreen) {
                        doc.msExitFullscreen();
                    }
                }
            };
        }
        </script>
        """,
        height=60,
    )



def get_letter(number: int) -> str:
    if 1 <= number <= 15:
        return "B"
    elif 16 <= number <= 30:
        return "I"
    elif 31 <= number <= 45:
        return "N"
    elif 46 <= number <= 60:
        return "G"
    else:
        return "O"


def init_state():
    """Inicializa o estado da sessão."""
    if "all_numbers" not in st.session_state:
        st.session_state.all_numbers = list(range(1, 76))  # 1 a 75
    if "remaining" not in st.session_state:
        st.session_state.remaining = st.session_state.all_numbers.copy()
    if "drawn" not in st.session_state:
        st.session_state.drawn = []
    if "last_number" not in st.session_state:
        st.session_state.last_number = None


def draw_number():
    """Sorteia um número aleatório entre os que ainda não saíram."""
    if not st.session_state.remaining:
        return None
    n = random.choice(st.session_state.remaining)
    st.session_state.remaining.remove(n)
    st.session_state.drawn.append(n)
    st.session_state.last_number = n
    return n


def reset_game():
    """Reinicia todo o bingo."""
    st.session_state.remaining = st.session_state.all_numbers.copy()
    st.session_state.drawn = []
    st.session_state.last_number = None


def speak_number(letter: str, number: int):
    """
    Toca um 'ding' e depois anuncia a letra + número
    tentando usar voz FEMININA em pt-BR, se existir.
    """

    # Ajusta pronúncia da letra O -> Ó
    speak_letter = "Ó" if letter == "O" else letter
    # Frase falada (com pausa natural entre letra e número)
    text = f"{speak_letter}, {number}"

    # Áudio ding em base64
    ding_base64 = (
        "data:audio/wav;base64,"
        "UklGRiQAAABXQVZFZm10IBAAAAABAAEAESsAACJWAAACABAAZGF0YQcAAAABAQEB"
        "AQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQ=="
    )

    html = f"""
    <script>
    (async () => {{
        const textToSpeak = "{text}";

        if (!window.lastSpokenBingo || window.lastSpokenBingo !== textToSpeak) {{

            // ---- DING ----
            const ding = new Audio("{ding_base64}");
            ding.volume = 0.9;
            ding.play();

            ding.onended = async () => {{
                // pequena pausa depois do ding
                await new Promise(r => setTimeout(r, 450));

                window.speechSynthesis.cancel();
                const utter = new SpeechSynthesisUtterance(textToSpeak);
                utter.lang = "pt-BR";
                utter.rate = 0.60;   // mais lenta
                utter.pitch = 1.0;
                utter.volume = 1.0;

                // ----------- BUSCAR VOZES -----------
                function getVoicesAsync() {{
                    return new Promise(resolve => {{
                        let voices = window.speechSynthesis.getVoices();
                        if (voices && voices.length > 0) {{
                            resolve(voices);
                        }} else {{
                            window.speechSynthesis.onvoiceschanged = () => {{
                                voices = window.speechSynthesis.getVoices();
                                resolve(voices);
                            }};
                        }}
                    }});
                }}

                const voices = await getVoicesAsync();
                console.log("🔊 Voices disponíveis:", voices);

                // filtra só vozes em português
                const ptVoices = voices.filter(v => 
                    v.lang && (v.lang.toLowerCase().startsWith("pt"))
                );

                // tenta achar voz feminina por nome
                let femaleVoice = ptVoices.find(v =>
                    /female|mulher|maria|luciana|camila|victoria|google português do brasil/i.test(v.name)
                );

                // se não achar, tenta pegar a ÚLTIMA voz pt (muitas vezes é feminina)
                if (!femaleVoice && ptVoices.length > 0) {{
                    femaleVoice = ptVoices[ptVoices.length - 1];
                }}

                // se ainda assim não tiver, usa qualquer voz
                const chosenVoice = femaleVoice || ptVoices[0] || voices[0];

                if (chosenVoice) {{
                    utter.voice = chosenVoice;
                    console.log("🎤 Usando voz:", chosenVoice.name, chosenVoice.lang);
                }} else {{
                    console.log("⚠️ Nenhuma voz encontrada, usando padrão do sistema.");
                }}

                window.speechSynthesis.speak(utter);
            }};

            window.lastSpokenBingo = textToSpeak;
        }}
    }})();
    </script>
    """

    components.html(html, height=0)



# =========================
# INICIALIZA ESTADO
# =========================
init_state()

# =========================
# LAYOUT
# =========================

st.markdown(
    """
    <h1 style='text-align: center; font-size: 4rem; margin-top: -20px;'>
        BINGO DA BIA & LEIDE
    </h1>
    """,
    unsafe_allow_html=True
)

fullscreen_button()

# Coluna esquerda = controle (menor) | direita = telão (maior)
col_left, col_right = st.columns([1, 2])

# =========================
# COLUNA ESQUERDA - CONTROLE
# =========================
with col_left:
    st.subheader("Controle do Bingo")

    # Botões de ação
    col_btn1, col_btn2 = st.columns([2, 1])

    with col_btn1:
        if st.button("🎲 Sortear próximo número", key="btn_sortear", use_container_width=True):
            n = draw_number()
            if n is None:
                st.warning("Todos os números já foram sorteados!")

    with col_btn2:
        if st.button("🔁 Reiniciar bingo", key="btn_reiniciar", use_container_width=True):
            reset_game()
            st.success("Bingo reiniciado!")

    st.markdown("---")

    # (Se quiser, dá pra colocar aqui futuramente: contagem de bolas, tempo, etc.)

# =========================
# COLUNA DIREITA - TELÃO
# =========================
with col_right:
    st.subheader("Número sorteado")

    last = st.session_state.last_number
    if last is not None:
        letter = get_letter(last)

        # Mostra o número grande
        st.markdown("<div class='big-container'>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="big-number">
                <span class="letter">{letter}</span>
                <span class="number">{last}</span>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown(
            f"<div class='big-label'>Letra <b>{letter}</b> • Número <b>{last}</b></div>",
            unsafe_allow_html=True
        )

        # 🔊 Fala a letra e o número
        speak_number(letter, last)

    else:
        st.info("Ainda não há número sorteado. Ao sortear, o número aparecerá em destaque aqui para a TV.")

    st.markdown("---")
    st.subheader("Histórico de números sorteados")

    if st.session_state.drawn:
        # Mostra últimos sorteados primeiro
        history_html = ""
        for n in reversed(st.session_state.drawn):
            letter = get_letter(n)
            history_html += f"<span class='history-pill'>{letter} {n}</span>"
        st.markdown(history_html, unsafe_allow_html=True)
    else:
        st.info("Nenhum número sorteado ainda.")

    st.markdown("---")
    st.subheader("Grade de números")

    # Monta grade de 1 a 75
    html_grid = "<div class='number-grid'>"
    for i in range(1, 76):
        css_class = "on" if i in st.session_state.drawn else "off"
        letter = get_letter(i)
        html_grid += f"<div class='number-cell {css_class}'>{letter} {i}</div>"
    html_grid += "</div>"

    st.markdown(html_grid, unsafe_allow_html=True)

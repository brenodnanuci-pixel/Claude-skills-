"""Animatic: one frame per beat (spoken line + scene note), timed to the ElevenLabs word timestamps."""
import subprocess, sys, textwrap, os
from PIL import Image, ImageDraw, ImageFont
F = "/usr/share/fonts/opentype/inter/"
BIG, SMALL, TAG = (ImageFont.truetype(F + "Inter-Black.otf", 86), ImageFont.truetype(F + "Inter-Bold.otf", 40),
                   ImageFont.truetype(F + "Inter-ExtraBold.otf", 44))
BGS = ["#111111", "#1b2a3a"]; ACCENT = "#ffd23f"
# beats: (start_s, spoken line shown, scene note for the editor)
R = {
 1: ("Grave 1. Corte em 10.", [
  (0, "Pare de gravar 10 vídeos por dia.", "rosto falando, close"),
  (2.009, "Grave 1 e corte em 10.", "mão ligando a câmera"),
  (3.82, "Fala 20 minutos sobre o que você sabe.", "plano aberto, pessoa sentada falando"),
  (6.606, "10 cortes de 30 segundos.", "timeline cheia de cortes no editor"),
  (9.567, "Cada corte começa na frase mais forte.", "corte pulando pro meio da fala"),
  (11.865, "1 gravação. 2 semanas de post.", "calendário enchendo"),
  (14.849, "Salva pra próxima gravação.", "rosto, mais perto"),
  (16.916, "1 vídeo.", "volta pro plano do início (loop)"),
  (17.81, "Não 10.", "volta pro plano do início (loop)")]),
 2: ("Não comece com seu nome", [
  (0, "Pare de começar o vídeo falando seu nome.", "\"oi, eu sou...\" sendo cortado na timeline"),
  (2.032, "Você perde metade das pessoas.", "feed rolando rápido"),
  (3.82, "Ninguém te conhece ainda.", "rosto"),
  (5.074, "Seu nome não segura ninguém.", "rosto, mais perto"),
  (6.316, "O resultado segura.", "print de resultado na tela"),
  (7.338, "3 vendas com 1 vídeo.", "número grande na tela"),
  (8.858, "Começa pelo que a pessoa ganha.", "rosto"),
  (10.368, "O nome vai no perfil.", "dedo tocando no perfil"),
  (11.401, "Salva e corta seu nome amanhã.", "rosto (loop com \"nome\")")]),
 3: ("Não precisa aparecer", [
  (0, "Não precisa aparecer pra vender com vídeo.", "mãos entrando no quadro"),
  (2.136, "Precisa de duas mãos.", "duas mãos abertas pra câmera"),
  (3.32, "Mão abrindo a embalagem.", "close na embalagem abrindo"),
  (4.563, "Mão mexendo no produto.", "produto girando na mão"),
  (5.805, "O antes e o depois.", "split antes/depois"),
  (7.477, "Microfone de R$ 100 e sua voz.", "mão segurando lapela"),
  (9.718, "Tímido não é desculpa.", "mão fazendo \"não\""),
  (10.716, "Salva e grava seu vídeo hoje.", "mãos saindo do quadro (loop)")]),
 4: ("O 1º segundo > câmera", [
  (0, "O primeiro segundo vale mais que a câmera.", "câmera cara na mesa, mão empurrando"),
  (2.159, "Mesmo uma de R$ 20 mil.", "close na etiqueta de preço"),
  (3.738, "O Instagram decide em 2 segundos.", "dedo rolando o feed"),
  (6.351, "Se a pessoa passou, a câmera não importa.", "vídeo sendo pulado"),
  (8.359, "Primeiro quadro: movimento.", "exemplo de abertura com movimento"),
  (9.741, "Primeira frase: o resultado.", "texto do resultado aparecendo"),
  (11.424, "Edita o começo antes do resto.", "timeline com o começo destacado"),
  (13.026, "Primeiro segundo.", "volta pra câmera (loop)"),
  (13.967, "Sempre.", "volta pra câmera (loop)")]),
 6: ("60s = R$ 3 a 15 mil?", [
  (0, "Vídeo de 60 segundos: de R$ 3 a 15 mil.", "rosto + valores na tela"),
  (2.949, "Te mostro o porquê.", "rosto, mais perto"),
  (3.994, "R$ 3 mil: um câmera, um dia, edição simples.", "um câmera sozinho gravando"),
  (6.409, "O do meio: roteiro, 2 câmeras, legenda, trilha.", "set com dois câmeras"),
  (8.963, "R$ 15 mil: equipe, locação, motion.", "bastidor de equipe completa"),
  (12.063, "A diferença não é a câmera.", "câmera na mesa"),
  (13.317, "É quantas pessoas pensam antes.", "reunião de roteiro"),
  (15.372, "Comenta PREÇO.", "tabela borrada"),
  (17.16, "Seus 60 segundos valem 3 ou 15?", "rosto (loop)")]),
}

def frame(path, i, text, scene, hook):
    im = Image.new("RGB", (1080, 1920), BGS[i % 2]); d = ImageDraw.Draw(im)
    d.text((80, 250), "ANIMATIC · RASCUNHO", font=SMALL, fill="#777777")
    d.text((80, 310), "CENA: " + scene, font=SMALL, fill="#aaaaaa")
    if i == 0:  # on-screen hook card, up at frame 1
        d.rounded_rectangle((70, 420, 850, 520), 18, fill=ACCENT)
        d.text((95, 440), hook, font=TAG, fill="#111111")
    lines = textwrap.wrap(text, 14)
    y = 1350 - len(lines) * 104  # bottom-anchored inside the safe zone (nothing below y=1440)
    for ln in lines:
        d.text((80, y), ln, font=BIG, fill=ACCENT if i == 0 else "white"); y += 104
    im.save(path)

def build(n):
    hook, beats = R[n]
    a = f"audio/r{n}.mp3"
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a]))
    os.makedirs(f"frames{n}", exist_ok=True)
    with open(f"frames{n}/list.txt", "w") as lst:
        for i, (t, text, scene) in enumerate(beats):
            end = beats[i + 1][0] if i + 1 < len(beats) else dur + 0.5
            p = f"f{i}.png"; frame(f"frames{n}/{p}", i, text, scene, hook)
            lst.write(f"file '{p}'\nduration {end - t:.3f}\n")
        lst.write(f"file '{p}'\n")  # concat demuxer needs the last file repeated
    assert beats[0][0] == 0 and all(b[0] < dur for b in beats)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-i", f"frames{n}/list.txt", "-i", a,
                    "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-c:a", "aac", "-shortest",
                    f"reel{n}_animatic.mp4"], check=True)

for n in (map(int, sys.argv[1:]) if sys.argv[1:] else R): build(n)

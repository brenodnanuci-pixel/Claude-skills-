if __name__ == '__main__':
    (H / 'tmp').mkdir(exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[1] == 'frames':
        outs = []
        for ts in map(float, sys.argv[2:]):
            render(H / 'tmp' / 'one.mp4', ts, ts + 1 / FPS); o = H / 'tmp' / f'f_{ts:06.2f}.jpg'
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(H / 'tmp' / 'one.mp4'), '-frames:v', '1', str(o)]); outs.append(str(o))
        subprocess.run([sys.executable, str(R / 'design' / 'safezone.py'), str(H / 'tmp' / '_frames_guia.jpg')] + outs)
        print('ok'); sys.exit()
    t_a, t_b = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (0.0, END)
    full = t_a == 0 and t_b == END
    vidf, aud = H / 'tmp' / 'video.mp4', H / 'tmp' / 'mix.wav'
    if full or not aud.exists() or '--audio' in sys.argv: mix_audio(aud)
    render(vidf, t_a, t_b)
    final = H / ('sao_jose_do_norte_final.mp4' if full else 'tmp/previa.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(vidf), '-ss', str(t_a), '-t', str(t_b - t_a), '-i', str(aud), '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', str(final)], check=True)
    print('ok', final)

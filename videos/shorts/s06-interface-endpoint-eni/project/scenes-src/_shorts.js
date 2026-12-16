    // ---- ショートの動きの部品（references/motion.md）。時刻はカットの中の秒。合図は行 id の置き換え（build.py の説明）で書く ----
    const tl = gsap.timeline({ paused: true });
    // カットの入り（whoosh と同時、t=0）: 横から入る / 下から入る / パッと出る
    const enterSlide = (s, t = 0, from = 1) => tl.fromTo(s, { xPercent: 100 * from, opacity: 1 }, { xPercent: 0, duration: 0.28, ease: "power3.out" }, t);
    const enterRise = (s, t = 0) => tl.fromTo(s, { y: 120, opacity: 0 }, { y: 0, opacity: 1, duration: 0.3, ease: "power3.out" }, t);
    const enterCut = (s, t = 0) => tl.set(s, { opacity: 1 }, t);
    // 部品が出る（pop と同時）
    const pop = (s, t) => tl.fromTo(s, { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.28, ease: "back.out(2.2)" }, t);
    const fadeIn = (s, t, d = 0.25) => tl.fromTo(s, { opacity: 0 }, { opacity: 1, duration: d }, t);
    const fadeOut = (s, t, d = 0.2) => tl.to(s, { opacity: 0, duration: d }, t);
    // 最初から見えていて、弾む（hook の 0 秒。最初のフレームを空にしない）
    const punch = (s, t) => tl.fromTo(s, { scale: 1.18 }, { scale: 1, duration: 0.3, ease: "back.out(3)" }, t);
    // 要点がドンと出る（hit と同時）: 大きく出て少し戻る
    const slam = (s, t) => tl.fromTo(s, { opacity: 0, scale: 1.8 }, { opacity: 1, scale: 1, duration: 0.22, ease: "power4.in" }, t)
      .fromTo(s, { scale: 1 }, { scale: 1.06, duration: 0.08, yoyo: true, repeat: 1 }, t + 0.22);
    // 強調の枠（ding と同時）
    const hl = (s, t, hold = 1.6) => tl.fromTo(s, { opacity: 0, scale: 1.25 }, { opacity: 1, scale: 1, duration: 0.22, ease: "back.out(2)" }, t).to(s, { opacity: 0, duration: 0.2 }, t + hold);
    // NG（buzz と同時）: 揺れる
    const shake = (s, t) => tl.fromTo(s, { x: 0 }, { keyframes: { x: [-18, 16, -12, 8, 0] }, duration: 0.36, ease: "none" }, t);
    // 数字が増える（例: countUp("#n", 0, 251, t)）
    const countUp = (s, a, b, t, d = 0.8) => { const o = { v: a }; tl.to(o, { v: b, duration: d, ease: "power2.out", onUpdate: () => { document.querySelector(s).textContent = Math.round(o.v); } }, t); };
    // 寄る・引く（zoom と同時）: .s-cam の中で、図の座標の矩形 [x, y, w, h] が枠いっぱいに見えるよう .s-stage を動かす
    const zoomTo = (cam, rect, t, d = 0.45) => {
      const c = document.querySelector(cam), st = c.querySelector(".s-stage");
      const [x, y, w, h] = rect, k = Math.min(c.clientWidth / w, c.clientHeight / h);
      tl.to(st, { scale: k, x: -x * k + (c.clientWidth - w * k) / 2, y: -y * k + (c.clientHeight - h * k) / 2, duration: d, ease: "power3.inOut" }, t);
    };

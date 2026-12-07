export function createVoiceInput(canvas, { onAudio, onChange, onError, onStop }) {
  let context;
  let stream;
  let input;
  let processor;
  let frame = 0;
  let starting = false;
  let listening = false;
  let sequence = 0;
  const history = new Float32Array(12288);
  const batch = new Float32Array(2560);
  let batchLength = 0;
  let resizeObserver;

  function draw() {
    frame = 0;
    if (!listening) return;
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    if (!width || !height) return;
    const scale = window.devicePixelRatio || 1;
    const pixelsWide = Math.round(width * scale);
    const pixelsHigh = Math.round(height * scale);
    if (canvas.width !== pixelsWide || canvas.height !== pixelsHigh) {
      canvas.width = pixelsWide;
      canvas.height = pixelsHigh;
    }
    const ctx = canvas.getContext("2d");
    ctx.setTransform(scale, 0, 0, scale, 0, 0);
    ctx.clearRect(0, 0, width, height);
    const center = height * .5;
    ctx.strokeStyle = "#cbb58a70";
    ctx.lineWidth = .65;
    ctx.beginPath();
    ctx.moveTo(1, center);
    ctx.lineTo(width - 1, center);
    ctx.stroke();

    const marks = Math.max(1, Math.floor(width / 2.55));
    const spacing = width / marks;
    const stride = history.length / marks;
    const amplitude = (center - 1.5) * 3;
    const ink = new Path2D();
    const retrace = new Path2D();
    for (let mark = 0; mark < marks; mark++) {
      let lo = 0;
      let hi = 0;
      const end = Math.floor((mark + 1) * stride);
      for (let i = Math.floor(mark * stride); i < end; i++) {
        lo = Math.min(lo, history[i]);
        hi = Math.max(hi, history[i]);
      }
      const top = Math.max(1.5, center - hi * amplitude);
      const bottom = Math.min(height - 1.5, center - lo * amplitude);
      const heightOfMark = bottom - top;
      if (heightOfMark < .6) continue;

      // PCM peaks set both ends of the mark. Only the pen angle varies.
      const x = (mark + .5) * spacing;
      const lean = Math.sin(mark * 2.21) * Math.min(.85, heightOfMark * .1);
      ink.moveTo(x - lean, top);
      ink.quadraticCurveTo(x + lean + .3, (top + bottom) / 2, x + lean, bottom);
      if (heightOfMark > 3.5) {
        retrace.moveTo(x - lean + .75, top + heightOfMark * .16);
        retrace.lineTo(x + lean + .8, bottom - heightOfMark * .12);
      }
    }
    ctx.lineCap = "round";
    ctx.strokeStyle = "#cbb58a85";
    ctx.lineWidth = .8;
    ctx.stroke(retrace);
    ctx.strokeStyle = "#f0d894";
    ctx.lineWidth = 1.23;
    ctx.stroke(ink);
  }

  function receive(buffer) {
    const samples = new Float32Array(buffer);
    history.copyWithin(0, samples.length);
    history.set(samples, history.length - samples.length);
    batch.set(samples, batchLength);
    batchLength += samples.length;
    if (batchLength === batch.length) {
      onAudio(batch.slice().buffer);
      batchLength = 0;
    }
    if (!frame) frame = requestAnimationFrame(draw);
  }

  function stop() {
    if (!context && !stream && !starting && !listening) return;
    sequence++;
    starting = false;
    listening = false;
    cancelAnimationFrame(frame);
    frame = 0;
    resizeObserver?.disconnect();
    history.fill(0);
    batchLength = 0;
    if (processor) {
      processor.port.onmessage = null;
      processor.disconnect();
    }
    input?.disconnect();
    stream?.getTracks().forEach((track) => track.stop());
    context?.close().catch(() => {});
    context = stream = input = processor = resizeObserver = null;
    onStop();
    onChange();
  }

  async function start() {
    if (starting || listening) return;
    if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia || !window.AudioContext) {
      onError("micUnavailable");
      return;
    }
    const id = ++sequence;
    starting = true;
    onChange();
    try {
      try { context = new AudioContext({ sampleRate: 16000 }); }
      catch { context = new AudioContext(); }
      const current = context;
      const resumed = current.resume();
      resumed.catch(() => {});
      const granted = await navigator.mediaDevices.getUserMedia({
        audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true, autoGainControl: true },
      });
      if (id !== sequence) {
        granted.getTracks().forEach((track) => track.stop());
        return;
      }
      stream = granted;
      await Promise.all([resumed, current.audioWorklet.addModule("/static/pcm-worklet.js")]);
      if (id !== sequence) return;

      input = current.createMediaStreamSource(stream);
      processor = new AudioWorkletNode(current, "cafe-pcm");
      processor.port.onmessage = ({ data }) => receive(data);
      const silent = current.createGain();
      silent.gain.value = 0;
      input.connect(processor);
      processor.connect(silent);
      silent.connect(current.destination);
      stream.getAudioTracks().forEach((track) => track.addEventListener("ended", () => {
        if (id === sequence) stop();
      }));
      starting = false;
      listening = true;
      onChange();
      resizeObserver = new ResizeObserver(() => {
        if (!frame) frame = requestAnimationFrame(draw);
      });
      resizeObserver.observe(canvas);
      draw();
    } catch (error) {
      if (id !== sequence) return;
      stop();
      onError(error.name === "NotAllowedError" ? "micDenied" : "micError");
    }
  }

  return { start, stop, get starting() { return starting; }, get listening() { return listening; } };
}

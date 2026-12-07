class CafePcmProcessor extends AudioWorkletProcessor {
  ratio = sampleRate / 16000;
  phase = 0;
  sum = 0;
  count = 0;
  buffer = new Float32Array(512);
  index = 0;

  process(inputs) {
    const channel = inputs[0]?.[0];
    if (!channel) return true;
    for (const sample of channel) {
      this.sum += sample;
      this.count++;
      this.phase++;
      if (this.phase >= this.ratio) {
        this.buffer[this.index++] = this.sum / this.count;
        this.phase -= this.ratio;
        this.sum = 0;
        this.count = 0;
        if (this.index === this.buffer.length) {
          this.port.postMessage(this.buffer.buffer, [this.buffer.buffer]);
          this.buffer = new Float32Array(512);
          this.index = 0;
        }
      }
    }
    return true;
  }
}

registerProcessor("cafe-pcm", CafePcmProcessor);

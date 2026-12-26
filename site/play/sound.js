// Every sound is made here from oscillators and noise, so there is nothing to download.
export class Sound {
  constructor() { this.on = true }
  /** Browsers only allow sound after a click or a key. */
  wake() {
    if (this.air) { this.air.resume(); return } const A = window.AudioContext; if (!A) return; const air = this.air = new A(); this.out = air.createGain(); this.out.gain.value = this.on ? .7 : 0; this.out.connect(air.destination)
    const noise = this.hiss = air.createBuffer(1, air.sampleRate, air.sampleRate), d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1
    this.engine = air.createGain(); this.engine.gain.value = 0; const low = this.low = air.createBiquadFilter(); low.type = 'lowpass'; low.frequency.value = 420; this.tones = [['sawtooth', 1], ['square', .5], ['triangle', 2.02]].map(([type, k]) => { const o = air.createOscillator(); o.type = type; o.frequency.value = 50 * k; o.connect(low); o.start(); return [o, k] }); low.connect(this.engine).connect(this.out)
  }
  mute(on) { this.on = !on; if (this.out) this.out.gain.setTargetAtTime(on ? 0 : .7, this.air.currentTime, .03) }
  ride(speed, gas, alive) { if (!this.air) return; const t = this.air.currentTime, v = Math.abs(speed), gear = v < 4 ? v / 4 : v < 8.5 ? .35 + (v - 4) / 7 : .45 + (v - 8.5) / 11, f = 44 + gear * 62 + gas * 6; for (const [o, k] of this.tones) o.frequency.setTargetAtTime(f * k, t, .05); this.low.frequency.setTargetAtTime(260 + gear * 500 + gas * 260, t, .06); this.engine.gain.setTargetAtTime(alive ? .05 + gas * .05 + gear * .02 : 0, t, .08) }
  /** A struck bar: two partials that die away. */
  bar(freq, when = 0, loud = .25, long = .9) { if (!this.air) return; const t = this.air.currentTime + when; for (const [k, a] of [[1, 1], [2.76, .35], [5.4, .12]]) { const o = this.air.createOscillator(), g = this.air.createGain(); o.frequency.value = freq * k; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(loud * a, t + .004); g.gain.exponentialRampToValueAtTime(.0004, t + long / k ** .5); o.connect(g).connect(this.out); o.start(t); o.stop(t + long + .1) } }
  burst(freq, long, loud, type = 'lowpass') { if (!this.air) return; const t = this.air.currentTime, s = this.air.createBufferSource(), f = this.air.createBiquadFilter(), g = this.air.createGain(); s.buffer = this.hiss; f.type = type; f.frequency.value = freq; g.gain.setValueAtTime(loud, t); g.gain.exponentialRampToValueAtTime(.001, t + long); s.connect(f).connect(g).connect(this.out); s.start(t, Math.random() * .5, long + .05) }
  // Pelog, one of the two scales of the gamelan
  taken() { [587, 634].forEach((f, i) => this.bar(f, i * .11)) }
  paid(hot) { (hot ? [440, 587, 634, 880] : [440, 415]).forEach((f, i) => this.bar(f, i * .1)) }
  over() { this.bar(98, 0, .5, 3.2); this.bar(147, .02, .2, 2.4) }
  tick() { this.bar(1175, 0, .12, .16) }
  tok() { [0, .16, .32].forEach((w, i) => this.bar(i % 2 ? 1010 : 860, w, .1, .07)) }
  crash(hard) { this.burst(900, .28, Math.min(.8, .25 + hard * .04)); this.bar(70, 0, .4, .3) }
  bump() { this.burst(260, .16, .6) }
  horn(deep) { if (!this.air) return; for (const [w, l] of deep ? [[0, .38]] : [[0, .09], [.15, .16]]) for (const f of deep ? [330, 415] : [560, 705]) { const t = this.air.currentTime + w, o = this.air.createOscillator(), g = this.air.createGain(); o.type = 'square'; o.frequency.value = f; g.gain.setValueAtTime(.055, t); g.gain.setValueAtTime(.055, t + l); g.gain.linearRampToValueAtTime(0, t + l + .02); o.connect(g).connect(this.out); o.start(t); o.stop(t + l + .05) } }
}

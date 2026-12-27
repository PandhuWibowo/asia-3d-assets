// Pictures in a quarter of their memory. They arrive as small WebP files, and the graphics chip itself packs them into BC7 blocks: four by four dots, two colours, and sixteen steps between them.
import * as THREE from 'three'

const VERTEX = `#version 300 es
void main() { gl_Position = vec4(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1., 0., 1.); }`
const FRAGMENT = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D map; uniform int level; uniform ivec2 size; uniform bool light; layout(location = 0) out uvec4 block;
vec4 dot4(ivec2 p) { vec4 c = texelFetch(map, min(p, size - 1), level); if (light) c.rgb = mix(c.rgb * 12.92, 1.055 * pow(c.rgb, vec3(1. / 2.4)) - .055, step(.0031308, c.rgb)); return c * 255.; }
// An end of the line in seven bits for each channel, and one more bit that all four share.
uvec4 whole(vec4 v, bool solid, out uint last) {
  uvec4 best; float least = 1e9;
  for (uint p = solid ? 1u : 0u; p < 2u; p++) { uvec4 q = uvec4(clamp(floor((v - float(p)) / 2. + .5), 0., 127.)); vec4 d = vec4(q * 2u + p) - v; float e = dot(d, d); if (e < least) { least = e; best = q; last = p; } }
  return best;
}
void main() {
  ivec2 at = ivec2(gl_FragCoord.xy) * 4; vec4 c[16], mid = vec4(0.); float clear = 255.; mat4 m = mat4(0.);
  for (int i = 0; i < 16; i++) { c[i] = dot4(at + ivec2(i & 3, i >> 2)); mid += c[i] / 16.; clear = min(clear, c[i].a); }
  for (int i = 0; i < 16; i++) { vec4 d = c[i] - mid; m += outerProduct(d, d); }
  vec4 way = m[0]; float most = m[0][0]; for (int k = 1; k < 4; k++) if (m[k][k] > most) { most = m[k][k]; way = m[k]; }
  for (int k = 0; k < 6; k++) { way = m * way; float l = length(way); if (l < 1e-6) { way = vec4(.5); break; } way /= l; }
  float a = 1e9, b = -1e9; for (int i = 0; i < 16; i++) { float t = dot(c[i] - mid, way); a = min(a, t); b = max(b, t); }
  vec4 lo = mid + way * a, hi = mid + way * b; float w[16];
  for (int k = 0; k < 2; k++) {  // the ends move to where the sixteen dots fit best
    vec4 d = hi - lo; float l = max(dot(d, d), 1e-4), aa = 0., ab = 0., bb = 0.; vec4 x = vec4(0.), y = vec4(0.);
    for (int i = 0; i < 16; i++) { w[i] = floor(clamp(dot(c[i] - lo, d) / l, 0., 1.) * 15. + .5) / 15.; float u = 1. - w[i]; aa += u * u; ab += u * w[i]; bb += w[i] * w[i]; x += u * c[i]; y += w[i] * c[i]; }
    float det = aa * bb - ab * ab; if (det < 1e-4) break; lo = clamp((x * bb - y * ab) / det, 0., 255.); hi = clamp((y * aa - x * ab) / det, 0., 255.);
  }
  uint p, q; bool solid = clear > 254.5; uvec4 A = whole(lo, solid, p), B = whole(hi, solid, q); vec4 r = vec4(A * 2u + p), d = vec4(B * 2u + q) - r; float l = max(dot(d, d), 1e-4); uint n[16];
  for (int i = 0; i < 16; i++) n[i] = uint(clamp(dot(c[i] - r, d) / l, 0., 1.) * 15. + .5);
  if (n[0] > 7u) { for (int i = 0; i < 16; i++) n[i] = 15u - n[i]; uvec4 s = A; A = B; B = s; uint t = p; p = q; q = t; }
  block = uvec4(64u | A.r << 7 | B.r << 14 | A.g << 21 | B.g << 28, B.g >> 4 | A.b << 3 | B.b << 10 | A.a << 17 | B.a << 24 | p << 31, q | n[0] << 1, 0u);
  for (int i = 1; i < 8; i++) block.z |= n[i] << (4 * i); for (int i = 8; i < 16; i++) block.w |= n[i] << (4 * (i - 8));
}`

export class Squeeze {
  static works(renderer) { return renderer.extensions.has('EXT_texture_compression_bptc') }
  constructor(renderer) {
    this.renderer = renderer; const gl = this.gl = renderer.getContext(), part = (kind, text) => { const s = gl.createShader(kind); gl.shaderSource(s, text); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s)); return s }
    const p = this.program = gl.createProgram(); gl.attachShader(p, part(gl.VERTEX_SHADER, VERTEX)); gl.attachShader(p, part(gl.FRAGMENT_SHADER, FRAGMENT)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p))
    this.at = Object.fromEntries(['map', 'level', 'size', 'light'].map(n => [n, gl.getUniformLocation(p, n)])); this.nothing = gl.createVertexArray(); this.frame = gl.createFramebuffer()
  }
  /** The same picture, packed and with all its smaller sizes, or null if its sides are no multiples of four. */
  pack(from, anisotropy = 4) {
    const { gl, renderer, at } = this, { width: w, height: h } = from.image, light = from.colorSpace === THREE.SRGBColorSpace; if (w % 4 || h % 4) return null
    const levels = [], read = gl.createTexture(), write = gl.createTexture(), many = Math.floor(Math.log2(Math.max(w, h))) + 1; renderer.state.reset()
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, read); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, null)
    gl.texStorage2D(gl.TEXTURE_2D, many, light ? gl.SRGB8_ALPHA8 : gl.RGBA8, w, h); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, from.image); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST_MIPMAP_NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST)
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, write); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32UI, w / 4, h / 4); gl.bindFramebuffer(gl.FRAMEBUFFER, this.frame); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, write, 0)
    gl.useProgram(this.program); gl.bindVertexArray(this.nothing); gl.uniform1i(at.map, 0); gl.uniform1i(at.light, light); for (const k of [gl.BLEND, gl.DEPTH_TEST, gl.CULL_FACE, gl.SCISSOR_TEST, gl.STENCIL_TEST, gl.POLYGON_OFFSET_FILL]) gl.disable(k); gl.colorMask(true, true, true, true); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null)
    for (let i = 0; i < many; i++) {
      const x = Math.max(1, w >> i), y = Math.max(1, h >> i), a = Math.ceil(x / 4), b = Math.ceil(y / 4), data = new Uint32Array(a * b * 4); gl.viewport(0, 0, a, b); gl.uniform1i(at.level, i); gl.uniform2i(at.size, x, y); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.readPixels(0, 0, a, b, gl.RGBA_INTEGER, gl.UNSIGNED_INT, data); levels.push({ data: new Uint8Array(data.buffer), width: x, height: y })
    }
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, null, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteTexture(read); gl.deleteTexture(write); renderer.resetState()
    const t = new THREE.CompressedTexture(levels, w, h, THREE.RGBA_BPTC_Format, THREE.UnsignedByteType, THREE.UVMapping, from.wrapS, from.wrapT, THREE.LinearFilter, THREE.LinearMipmapLinearFilter, anisotropy, from.colorSpace)
    Object.assign(t, { name: from.name, channel: from.channel, needsUpdate: true }); renderer.initTexture(t); t.mipmaps = []; return t
  }
}

s=open('site/viewer.js').read()
def r(a,b):
    global s; assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
r("#elif KIND == 1\n","#elif KIND == 4\n  float ndv = abs(dot(normalize(vNormal), normalize(vViewPosition)));\n  float qh = vObj.x * .5 + vObj.y + vObj.z * .7, wh = fwidth(qh * 260.0), lh = abs(fract(qh * 260.0) - .5) * 2.0;\n  float dh = smoothstep(.98, .50, tone) * .55 + smoothstep(.62, .30, ndv) * .35;\n  float hh = (1.0 - smoothstep(dh - wh, dh + wh, lh)) * step(.04, dh); hh = mix(hh, dh * .8, smoothstep(.6, 1.4, wh));\n  float lw = fwidth(ndv); hh = max(hh, 1.0 - smoothstep(.20, .20 + max(lw, .06), ndv));\n  inkc = mix(min(diffuseColor.rgb, vec3(.965)), vec3(.012), clamp(hh, 0., 1.) * .95);\n#elif KIND == 1\n")
i=s.index("// ---- camera"); s=s[:i]
r("m.name === 'coat' ?","m.name === 'coat' || m.name === 'teeth' ?")
r("teeth","teeth") if 0 else None
r("metal: 3 };","metal: 3, hand: 4, shirt_cuff: 0, teeth: 1 };")
r("sun.shadow.autoUpdate = false;","sun.shadow.autoUpdate = true;")
r("{ left: -.6, right: .6, top: .6, bottom: -.7, near: .1, far: 4 }","{ left: -.85, right: .85, top: .5, bottom: -1.25, near: .1, far: 5 }")
r("vertexShader: `uniform vec2 uRes; uniform float uW; void main(){ vec4 p = projectionMatrix * modelViewMatrix * vec4(position,1.);\n    vec3 n = normalize(normalMatrix * normal);",
"""vertexShader: `#include <common>
    #include <morphtarget_pars_vertex>
    #include <skinning_pars_vertex>
    uniform vec2 uRes; uniform float uW; void main(){
    #include <beginnormal_vertex>
    #include <skinbase_vertex>
    #include <skinnormal_vertex>
    #include <begin_vertex>
    #include <morphinstance_vertex>
    #include <morphtarget_vertex>
    #include <skinning_vertex>
    vec4 p = projectionMatrix * modelViewMatrix * vec4(transformed,1.);
    vec3 n = normalize(normalMatrix * objectNormal);""")
s=s.replace("$('#c')","document.querySelector('canvas')").replace("Object.assign(ctl,","0&&Object.assign(ctl,")
open('site_an/scene.js','w').write(s+"\nexport { THREE, renderer, scene, cam, ctl, sun, fill, uni, dress, outline, outlines, mats, size, GLTFLoader, MeshoptDecoder, U };\n")

s=open('site_an/scene.js').read(); s=s.replace("p.z += .0004 * p.w;","p.z += uB * p.w;").replace("uniform vec2 uRes; uniform float uW; void main(){","uniform vec2 uRes; uniform float uW, uB; void main(){").replace("uW: { value: 2.2 }","uW: { value: 2.2 }, uB: { value: .0004 }"); open('site_an/scene.js','w').write(s)

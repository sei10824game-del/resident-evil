#version 150

#moj_import <fog.glsl>

// Sampler0 = colour with body-space blotch noise in alpha (0 = hole), Sampler3 = normal xy / gloss / 1 - glow. Vertex alpha carries state, not opacity:
// 1.0 .. 0.5 = unhurt .. torn open, 0.5 .. 0.1 = the corpse dissolving.
uniform sampler2D Sampler0;
uniform sampler2D Sampler3;

uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
uniform vec3 Light0_Direction;
uniform vec3 Light1_Direction;

in float vertexDistance;
in vec4 vertexColor;
in vec4 lightMapColor;
in vec4 overlayColor;
in vec2 texCoord0;
in vec3 viewPos;
in vec3 viewNormal;

out vec4 fragColor;

void main() {
    vec4 albedo = texture(Sampler0, texCoord0);
    if (albedo.a < 0.16) discard;
    vec4 mat = texture(Sampler3, texCoord0);
    float glow = 1.0 - mat.a;
    float gloss = mat.b;

    float state = vertexColor.a;
    float hurt = clamp((1.0 - state) * 2.0, 0.0, 1.0), melt = clamp((0.5 - state) * 2.5, 0.0, 1.0);
    float b = clamp((albedo.a - 0.251) / 0.749, 0.0, 1.0);
    if (melt > 0.0 && b < melt * 1.05) discard;

    // tangent frame from screen derivatives
    vec3 N = normalize(viewNormal), V = normalize(-viewPos);
    vec3 dp1 = dFdx(viewPos), dp2 = dFdy(viewPos); vec2 du1 = dFdx(texCoord0), du2 = dFdy(texCoord0);
    vec3 dp2p = cross(dp2, N), dp1p = cross(N, dp1);
    vec3 T = dp2p * du1.x + dp1p * du2.x, B = dp2p * du1.y + dp1p * du2.y;
    float inv = max(dot(T, T), dot(B, B));
    vec2 nxy = mat.rg * 2.0 - 1.0;
    float far = smoothstep(26.0, 8.0, vertexDistance);
    if (inv > 1e-12) { float s = inversesqrt(inv); N = normalize(N * sqrt(max(0.05, 1.0 - dot(nxy, nxy))) + (T * nxy.x + B * nxy.y) * s * far); }

    // wounds open where the blotch noise is highest first
    vec3 base = albedo.rgb;
    if (hurt > 0.02) {
        float cut = 1.0 - hurt * 0.42, w = smoothstep(cut, cut + 0.10, b), rim = smoothstep(cut - 0.09, cut, b) * (1.0 - w);
        vec3 flesh = mix(vec3(0.30, 0.02, 0.02), vec3(0.52, 0.07, 0.06), 0.5 + 0.5 * sin(b * 60.0));
        float dark = clamp(dot(base, vec3(0.6)) * 2.2 + 0.25, 0.25, 1.0);
        base = mix(base, base * vec3(0.55, 0.22, 0.20), rim * 0.8 * (1.0 - glow));
        base = mix(base, flesh * dark, w * 0.88 * (1.0 - glow));
        gloss = mix(gloss, 0.95, max(w, rim * 0.6));
    }

    vec3 L0 = normalize(Light0_Direction), L1 = normalize(Light1_Direction);
    float d0 = max(0.0, dot(L0, N)), d1 = max(0.0, dot(L1, N));
    float diff = min(1.0, (d0 + d1) * 0.62 + 0.36);
    float occ = vertexColor.r;
    vec3 color = base * diff * mix(vec3(occ), vec3(1.0), glow);

    // wet / metallic highlights and a faint rim that separates dark bodies from dark rooms
    float sh = mix(9.0, 70.0, gloss * gloss);
    float spec = pow(max(0.0, dot(N, normalize(L0 + V))), sh) + pow(max(0.0, dot(N, normalize(L1 + V))), sh) * 0.7;
    float fres = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 4.0);
    color += (vec3(spec) * gloss * gloss * 0.55 + fres * (0.05 + 0.20 * gloss)) * mix(vec3(0.85), base * 1.6 + 0.1, 0.45) * occ;

    color = mix(overlayColor.rgb, color, mix(1.0, overlayColor.a, 0.75));
    color *= lightMapColor.rgb;
    color = mix(color, base * 1.35, glow);
    if (melt > 0.0) color = mix(color, vec3(0.10, 0.02, 0.01), smoothstep(0.12, 0.0, b - melt * 1.05));
    fragColor = linear_fog(vec4(color, 1.0) * vec4(ColorModulator.rgb, 1.0), vertexDistance, FogStart, FogEnd, FogColor);
}

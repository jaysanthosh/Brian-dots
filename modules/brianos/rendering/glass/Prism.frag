#version 440
// BrianOS Prism material, 2026-12-22. Qt Quick supplies its standard textured quad.
// Distances are in item coordinates. Only texture lookup uses screen units.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 result;
layout(std140, binding = 0) uniform Material {
    mat4 qt_Matrix;
    float qt_Opacity;
    vec4 bounds;
    vec4 viewport;
    vec4 plate;
    vec4 optics;
    vec4 finish;
    vec2 shade;
#ifdef SEARCH
    vec4 shortcut0;
    vec4 shortcut1;
    vec4 shortcut2;
    vec4 shortcut3;
#endif
};
layout(binding = 1) uniform sampler2D scene;

#ifdef SEARCH
// Each shortcut joins only within its moving collar. At zero radius the
// shape is absent, and at zero collar the two silhouettes are independent.
vec3 joinButton(vec3 edge, vec2 p, vec4 circle) {
    if (circle.z <= 0.0) return edge;
    float side = edge.x;
    vec2 offset = p - circle.xy;
    float radial = length(offset);
    float disc = radial - circle.z;
    vec2 normal = offset / max(0.001, radial);
    float span = min(circle.w, 1.5 * circle.z);
    float proximity = max(0.0, 1.0 - abs(side - disc) / max(span, 0.001));
    float blend = 0.5 * proximity * proximity;
    float weight = side < disc ? blend : 1.0 - blend;
    return vec3(min(side, disc) - span * proximity * blend / 3.0, mix(edge.yz, normal, weight));
}
#endif

// Tiny ordered noise: hides 8-bit banding in soft gradients without grain.
float grain(vec2 p) {
    p = fract(p * vec2(0.1031, 0.1030));
    p += dot(p, p.yx + 33.33);
    return fract((p.x + p.y) * p.x);
}

// Rotated five-tap footprint: softer than a cross, cheaper than a blur pass.
vec3 glassSample(vec2 uv, vec2 stepUV) {
    vec2 o = vec2(1.12, 0.0) * stepUV;
    float a = 0.9238795;
    float b = 0.3826834;
    vec2 d1 = vec2(a, b) * o.x;
    vec2 d2 = vec2(-b, a) * o.x;
    return 0.28 * texture(scene, uv).rgb
         + 0.18 * (texture(scene, uv + d1).rgb + texture(scene, uv - d1).rgb
                 + texture(scene, uv + d2).rgb + texture(scene, uv - d2).rgb);
}

void main() {
    vec2 point = qt_TexCoord0 * bounds.xy;
    vec2 local = point - plate.xy - plate.zw * 0.5;
    float radius = min(optics.x, 0.5 * min(plate.z, plate.w));
    vec2 corner = abs(local) - (plate.zw * 0.5 - radius);
    vec2 outside = max(corner, 0.0);
    float radial = length(outside);
    vec2 axis = corner.x > corner.y ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
    vec2 direction = sign(local) * (radial > 0.001 ? outside / radial : axis);
    float distanceToEdge = radial + min(max(corner.x, corner.y), 0.0) - radius;
#ifdef SEARCH
    vec3 edge = vec3(distanceToEdge, direction);
    edge = joinButton(edge, point, shortcut0);
    edge = joinButton(edge, point, shortcut1);
    edge = joinButton(edge, point, shortcut2);
    edge = joinButton(edge, point, shortcut3);
    distanceToEdge = edge.x;
    direction = edge.yz;
#endif
    // Analytic, slightly soft coverage for the rounded silhouette.
    float aa = max(0.001, fwidth(distanceToEdge) * 0.75);
    float mask = 1.0 - smoothstep(-aa, aa, distanceToEdge);
    if (mask <= 0.0) {
        result = vec4(0.0);
        return;
    }

    // A polished bevel bends most at its shoulder, then relaxes to a flat
    // pane. Keep the displacement bounded on narrow controls.
    float depth = max(0.0, -distanceToEdge);
    float band = min(optics.y, 0.42 * min(plate.z, plate.w));
    float t = clamp(depth / max(band, 0.001), 0.0, 1.0);
    float relax = 1.0 - t;
    float curve = relax * relax * (0.58 + 3.35 * t);
    vec2 sourcePoint = point - direction * (0.9 * band * curve);
#ifndef SEARCH
    sourcePoint -= local * optics.z / (1.0 + optics.z);
#endif
    vec2 stepUV = bounds.zw / viewport.zw;
    vec2 uv = viewport.xy / viewport.zw + sourcePoint * stepUV;
    vec3 tint = glassSample(uv, stepUV);

    // Physically inspired dispersion: red bends outward, blue inward, with a
    // smooth falloff so the fringe stays a hairline instead of a colored halo.
    float dispersion = optics.w * curve * 0.15;
    if (dispersion > 0.001) {
        vec2 split = direction * stepUV * dispersion;
        tint.r = mix(tint.r, texture(scene, uv + split).r, 0.68);
        tint.b = mix(tint.b, texture(scene, uv - split).b, 0.68);
        tint.g = mix(tint.g, texture(scene, uv + split * 0.25).g, 0.35);
    }

    float brightness = dot(tint, vec3(0.25, 0.65, 0.10));
    tint = mix(vec3(brightness), tint, finish.z);
    tint *= 1.0 - shade.y * smoothstep(shade.x - 0.08, 1.02, brightness);

    // Edge light: a tight glint on the shoulder plus a wide directional sheen
    // across the top-left of the pane and a soft bottom inner shade for depth.
    float rim = 1.0 - smoothstep(0.0, max(finish.x, 0.001), depth);
    float glint = rim * rim;
    float key = dot(direction, vec2(-0.5547, -0.8321));
    float specular = 0.12 + 0.78 * max(key, 0.0) * (0.55 + 0.45 * max(key, 0.0)) + 0.10 * key;
    vec3 light = vec3(0.94, 0.97, 1.0);
    tint += light * (glint * finish.y * specular);
    float wash = smoothstep(0.18, 1.0, clamp(0.5 - local.y / max(plate.w, 1.0), 0.0, 1.0));
    tint += light * (wash * wash * finish.y * 0.24);
    float lower = smoothstep(0.1, 1.0, clamp(0.5 + local.y / max(plate.w, 1.0), 0.0, 1.0));
    tint *= 1.0 - lower * lower * 0.05 * (1.0 - glint);

    // Quarter-step dither before 8-bit output keeps large gradients silky.
    tint += (grain(point) - 0.5) / 255.0;
    float coverage = mask * qt_Opacity * mix(finish.w, 1.0, glint * 0.9);
    result = vec4(clamp(tint, 0.0, 1.0) * coverage, coverage);
}

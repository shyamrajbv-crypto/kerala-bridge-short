// Kerala river valley surface shader hooks for animation-engine.
uniform float splashT;

float k_river_half_width(float z){
    return 11.8 + 1.4*sin(z*0.09) + 0.7*cos(z*0.21);
}

void deform(inout vec3 P, inout vec3 N){
    // Gentle rolling micro-undulation on tropical banks outside bridge piers.
    float bankMask = smoothstep(13.0, 20.0, abs(P.x));
    P.y += bankMask * 0.22 * (noise(P.xz*0.045) - 0.5);
}

void paint(inout vec3 col, int k, vec3 P, vec3 n, float nl, float a, float grit){
    float lit = 0.28 + 0.72*smoothstep(-0.18, 0.58, nl);

    if(k == 20){
        // Replace default snow terrain with lush Kerala hills, mossy banks & red laterite paths.
        float distRiver = abs(P.x) - k_river_half_width(P.z);
        float texA = noise(P.xz*0.09);
        float texB = noise(P.xz*0.33 + vec2(3.1, 1.7));

        vec3 mud      = vec3(0.24, 0.16, 0.11);
        vec3 grassLo  = vec3(0.08, 0.34, 0.11);
        vec3 grassHi  = vec3(0.22, 0.53, 0.16);
        vec3 jungle   = vec3(0.05, 0.24, 0.09);
        vec3 laterite = vec3(0.56, 0.24, 0.14);

        vec3 base = mix(grassLo, grassHi, smoothstep(0.28, 0.74, texA*0.7 + texB*0.3));
        // Deeper emerald on steeper hills
        base = mix(jungle, base, smoothstep(0.55, 0.90, n.y));
        // Warm Kerala red-laterite dirt footpath leading to both bridges
        float pathZ = min(abs(P.z - 0.0), abs(P.z + 18.0));
        float pathMask = (1.0 - smoothstep(1.9, 3.6, pathZ)) * smoothstep(12.8, 14.5, abs(P.x)) * (1.0 - smoothstep(28.0, 38.0, abs(P.x)));
        base = mix(base, laterite * (0.88 + 0.24*texB), pathMask * 0.92);
        // Dark wet riverbank earth near water line
        float shore = 1.0 - smoothstep(0.05, 1.65, P.y);
        base = mix(base, mud, shore * 0.85);
        // Distance hill mist tint
        base = mix(base, vec3(0.07, 0.23, 0.19), smoothstep(26.0, 58.0, abs(P.x)));

        vec3 tint = mix(vec3(0.32, 0.38, 0.48), vec3(1.18, 1.02, 0.80), lit);
        col = base * tint + 0.045*grit;
        // Subtle warm dawn bounce on upward slopes
        col += vec3(0.04, 0.06, 0.01) * sat(n.y) * lit;
    }

    if(k == 49){
        // Animated emerald-teal Kerala monsoon river with foam & splash ring.
        vec2 flow = P.xz * 0.16 + vec2(0.0, tm * 0.28);
        vec2 flow2 = P.xz * 0.38 - vec2(tm * 0.08, -tm * 0.42);
        float w1 = noise(flow);
        float w2 = noise(flow2);
        float ripple = sin(P.x*1.15 + P.z*0.7 + tm*2.6 + w1*4.0) * 0.5 + 0.5;
        vec3 deepEmerald = vec3(0.025, 0.22, 0.21);
        vec3 midTeal     = vec3(0.05, 0.44, 0.36);
        vec3 foam        = vec3(0.88, 0.96, 0.94);

        vec3 water = mix(deepEmerald, midTeal, smoothstep(0.25, 0.78, w1*0.6 + w2*0.4));
        // Golden sunrise streak reflection
        vec3 refl = reflect(-normalize(eye - P), normalize(vec3(0.0, 1.0, 0.0) + 0.09*vec3(w1-0.5, 0.0, w2-0.5)));
        float sunGlint = pow(sat(dot(refl, light)), 26.0);
        water += vec3(1.25, 0.86, 0.46) * sunGlint * 0.95;
        // Ambient sky sheen
        water += vec3(0.18, 0.30, 0.34) * pow(1.0 - sat(dot(normalize(eye-P), vec3(0,1,0))), 3.0);
        // Whitewater shoreline foam
        float edge = abs(P.x) - (k_river_half_width(P.z) - 1.1);
        float bankFoam = smoothstep(-0.6, 0.9, edge) * (0.45 + 0.55*w2);
        water = mix(water, foam, sat(bankFoam * 0.65));
        // Soft flowing streaks
        water = mix(water, foam, smoothstep(0.83, 0.96, ripple * w2) * 0.30);

        // Expanding concentric foam splash rings when rival bridge collapses (splashT >= 0)
        if(splashT >= 0.0 && splashT < 3.5){
            float rd = length(P.xz - vec2(0.8, 0.1));
            float r1 = 1.2 + splashT * 4.4;
            float r2 = 0.4 + max(0.0, splashT - 0.18) * 3.1;
            float ring1 = exp(-sq((rd - r1) / (0.55 + splashT*0.25))) * (1.0 - smoothstep(0.0, 3.0, splashT));
            float ring2 = exp(-sq((rd - r2) / 0.45)) * (1.0 - smoothstep(0.0, 2.4, splashT));
            float core  = exp(-sq(rd / (2.6 + splashT*0.4))) * (1.0 - smoothstep(0.0, 2.8, splashT));
            water = mix(water, vec3(0.95, 0.99, 0.98), sat((ring1*0.95 + ring2*0.75 + core*0.85)));
        }
        col = water;
    }

    if(k == 23){
        // Sunlit Kerala coconut palm fronds
        vec3 shadePalm = vec3(0.05, 0.24, 0.07);
        vec3 litPalm   = vec3(0.24, 0.56, 0.14);
        vec3 rimPalm   = vec3(0.58, 0.72, 0.19);
        float tip = smoothstep(0.35, 1.0, a);
        col = mix(shadePalm, litPalm, smoothstep(-0.25, 0.55, nl)) + rimPalm * tip * 0.16 * lit;
        col += 0.04*grit;
    }

    if(k == 22){
        // Ringed coconut palm bark
        float rings = 0.5 + 0.5*sin(P.y * 13.0 + noise(P.xz*0.4)*3.0);
        col = mix(vec3(0.26, 0.17, 0.12), vec3(0.46, 0.32, 0.22), rings) * (0.42 + 0.62*sat(nl+0.15));
    }

    if(k == 38){
        // Kerala terracotta Mangalore roof tiles with scalloped shadow grooves
        float rib = 0.5 + 0.5*sin((P.x + P.z) * 14.0);
        float row = fract(P.y * 2.8);
        vec3 tileDark = vec3(0.42, 0.11, 0.07);
        vec3 tileLit  = vec3(0.76, 0.25, 0.13);
        col = mix(tileDark, tileLit, 0.45*rib + 0.55*smoothstep(0.05, 0.55, row));
        col *= mix(vec3(0.42, 0.32, 0.42), vec3(1.22, 1.04, 0.85), lit);
    }

    if(k == 47){
        // Warm ivory lime-washed Kerala walls
        float damp = 1.0 - smoothstep(4.2, 5.4, P.y);
        vec3 creamWall = vec3(0.96, 0.90, 0.76);
        col = mix(creamWall, vec3(0.68, 0.58, 0.45), damp * 0.35);
        col *= mix(vec3(0.46, 0.40, 0.56), vec3(1.20, 1.04, 0.86), lit);
    }

    if(k == 44){
        // Rich oiled Kerala teak wood
        float grain = 0.5 + 0.5*sin(P.x*22.0 + P.z*7.0 + a*6.0);
        col = mix(vec3(0.24, 0.12, 0.07), vec3(0.49, 0.27, 0.14), grain) * (0.38 + 0.68*lit);
    }

    if(k == 25){
        // Warm Kerala red laterite stone masonry piers
        vec3 latStone = mix(vec3(0.36, 0.14, 0.09), vec3(0.60, 0.24, 0.15), noise(P.xz*1.4 + P.y));
        col = latStone * (0.42 + 0.64*lit) + 0.04*grit;
    }

    if(k == 43){
        // Warm splintered Kerala teak wood chunks (replaces default white snow chunks)
        float grain = 0.5 + 0.5*sin((P.x + P.z)*18.0 + a*5.0);
        col = mix(vec3(0.28, 0.13, 0.06), vec3(0.62, 0.34, 0.15), grain) * (0.45 + 0.72*lit);
        col += vec3(0.22, 0.14, 0.05) * pow(1.0 - sat(dot(n, normalize(eye-P))), 2.5);
    }

    if(k == 24){
        // Replace unused snow material (if ever hit on props) with sunlit coconut-husk/mossy cream
        col = mix(vec3(0.46, 0.36, 0.18), vec3(0.68, 0.56, 0.26), lit);
    }
}

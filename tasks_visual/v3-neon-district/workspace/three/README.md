# Three.js r170 (pinned)

Use an import map in scene.html so the add-ons find Three.js:

```html
<script type="importmap">
{ "imports": { "three": "./three/three.module.min.js", "three/addons/": "./three/addons/" } }
</script>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
</script>
```

Included add-ons (under addons/): controls/OrbitControls, postprocessing/EffectComposer, RenderPass,
UnrealBloomPass, OutputPass, ShaderPass (with Pass, MaskPass and the shaders they need), geometries/RoundedBoxGeometry,
utils/BufferGeometryUtils, math/SimplexNoise. Nothing else is available. MIT licence in LICENSE.

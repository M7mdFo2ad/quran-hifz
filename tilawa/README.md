Speech engine for the recitation check («راجع» in `index.html`): Tilawa `@tilawa/core` 2.5.1 (MIT, github.com/yazinsai/tilawa), its v3 models ("full" on computers, "lite" on phones),
and onnxruntime-web 1.30.0 (MIT, Microsoft). Quran reference text: Tanzil (tanzil.net). Telemetry is switched off; audio never leaves the device.
`tilawa.js` is an esbuild bundle of `createTilawa` and `prepareMicrophone` from `@tilawa/core/web`.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
  <img src="assets/banner-light.svg" width="720" alt="Argen Zhukeev. Flutter packages that feel native — and some that are.">
</picture>

Flutter engineer in Bishkek, Kyrgyzstan. I write open-source packages for the places where Flutter meets the platform: rendering and fragment shaders, FFI, camera plugins.

### Packages

- **[spoiler_widget][spoiler]** [![pub.dev version][spoiler-v]][spoiler-pub] [![likes on pub.dev][spoiler-likes]][spoiler-pub] [![downloads per month][spoiler-dm]][spoiler-pub]\
  The spoiler effect from Telegram for text, text fields and any widget: a particle cover with tap, hold, hover and scratch-off reveals, GPU rendering and custom fragment shaders. [Try the live demo](https://zhukeev.github.io/spoiler_widget/).
- **[cupertino_grid][grid]** [![pub.dev version][grid-v]][grid-pub]\
  The pinch-to-zoom grid from iOS Photos: the photo under your fingers stays under them while the cells morph between column counts, then the grid settles on the nearest one. [How it was built][grid-article].
- **[imagekit_ffi][imagekit]** [![pub.dev version][imagekit-v]][imagekit-pub]\
  Image codecs and manipulations for Dart and Flutter through native assets and FFI: JPEG, PNG, WebP, GIF, AVIF, JPEG XL, TIFF, BMP and QOI, with animation, lossless JPEG transforms, and resize, rotate, flip and crop in native memory.
- **[camera_frame][camera]** [![pub.dev version][camera-v]][camera-pub]\
  Flutter's `camera` plugin with drop-in additions for computer vision, kept in step with upstream: save the current preview frame as a JPEG without pausing the camera, and cap the rate of streamed frames.
- **[symbolize][symbolize]** [![pub.dev version][symbolize-v]][symbolize-pub]\
  Turns obfuscated Dart and Flutter release stack traces back into function names: it archives the debug symbols of every build and picks the right file by build id. A CLI, a library and a desktop app.

### Upstream

Torch strength control for Flutter's official `camera` plugin: a [proposal](https://github.com/flutter/flutter/issues/197583) and [five open pull requests](https://github.com/flutter/packages/pulls?q=is%3Apr+author%3Azhukeev) that cover the platform interface, Android (Camera2 and CameraX), iOS and the app-facing API.

### Writing

- [Rebuilding the Apple Photos Grid in Flutter: From a Pinch Gesture to a Mathematical Model][grid-article] (Medium). How cupertino_grid works: logarithmic zoom, one shared lattice instead of per-tile animations, focal-point anchoring, and separate timing for reflow and crossfade.
- [Когда важна каждая миллисекунда: оптимизация съёмки для CV и AR](https://habr.com/ru/companies/2gis/articles/958550/) (Habr, in Russian). How a Flutter app got steady, low-latency frame capture for computer vision and AR, going from `RepaintBoundary` to native processing in C and Java. Written with Ruslan Tsitser for the 2GIS blog; `camera_frame` came out of this work.

### Now

- An interactive map of Flutter's internals.
- Flutter engine startup time on iOS.

### Contact

[LinkedIn](https://www.linkedin.com/in/argen-zhukeev/)

[spoiler]: https://github.com/zhukeev/spoiler_widget
[spoiler-pub]: https://pub.dev/packages/spoiler_widget
[spoiler-v]: https://img.shields.io/pub/v/spoiler_widget?color=blue
[spoiler-likes]: https://img.shields.io/pub/likes/spoiler_widget
[spoiler-dm]: https://img.shields.io/pub/dm/spoiler_widget
[grid]: https://github.com/zhukeev/cupertino_grid
[grid-pub]: https://pub.dev/packages/cupertino_grid
[grid-v]: https://img.shields.io/pub/v/cupertino_grid?color=blue
[grid-article]: https://medium.com/@zhukeev/rebuilding-the-apple-photos-grid-in-flutter-from-a-pinch-gesture-to-a-mathematical-model-b3ad900cd6c1
[imagekit]: https://github.com/zhukeev/imagekit_ffi
[imagekit-pub]: https://pub.dev/packages/imagekit_ffi
[imagekit-v]: https://img.shields.io/pub/v/imagekit_ffi?color=blue
[camera]: https://github.com/zhukeev/camera_frame
[camera-pub]: https://pub.dev/packages/camera_frame
[camera-v]: https://img.shields.io/pub/v/camera_frame?color=blue
[symbolize]: https://github.com/zhukeev/symbolize
[symbolize-pub]: https://pub.dev/packages/symbolize
[symbolize-v]: https://img.shields.io/pub/v/symbolize?color=blue

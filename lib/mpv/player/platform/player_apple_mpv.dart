import '../player_native.dart';
import '../video_rect_support.dart';

/// OnyzTV addition: upstream's iOS/macOS mpv backend, plus [VideoRectSupport].
///
/// Upstream's Apple video layer always fills the window; OnyzTV also shows video
/// inside watch-party tiles, so the layer follows the [Video] widget's bounds
/// (`setVideoRect` / `vyseSetVideoRect` in Runner/MpvPlayer, marked "OnyzTV").
class PlayerAppleMpv extends PlayerNative with VideoRectSupport {
  PlayerAppleMpv();
}

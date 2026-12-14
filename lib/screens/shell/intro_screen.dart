import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../core/theme.dart';
import '../../data/catalog/tmdb.dart';
import 'shell.dart';
import '../../data/profiles/profiles.dart';
import '../profiles/profiles_page.dart' show WhoIsWatchingPage;

/// Boot animation: the helm fades up in the dark, the eyes draw outward like filaments, sputter,
/// flash on, a light sweep crosses the helm, then the wordmark rises in. Everything sits on one
/// centred column, and every glow is anchored to the eyes themselves.
class IntroScreen extends StatefulWidget {
  const IntroScreen({super.key});

  @override
  State<IntroScreen> createState() => _IntroScreenState();
}

class _IntroScreenState extends State<IntroScreen> with SingleTickerProviderStateMixin {
  // (the boot animation plays in full everywhere: it is shown once, over nothing else)
  late final _c = AnimationController(vsync: this, duration: const Duration(milliseconds: 3600), animationBehavior: AnimationBehavior.preserve);
  bool _leaving = false;

  Animation<double> _seg(double a, double b, [Curve curve = Curves.easeOutCubic]) =>
      CurvedAnimation(parent: _c, curve: Interval(a, b, curve: curve));

  late final _helm = _seg(0, .24);
  late final _reveal = _seg(.22, .38, Curves.easeInOutCubic);
  late final _power = TweenSequence([
    TweenSequenceItem(tween: ConstantTween(.12), weight: 38), // ember while drawing
    TweenSequenceItem(tween: Tween(begin: .12, end: .9), weight: 3),
    TweenSequenceItem(tween: Tween(begin: .9, end: .2), weight: 3),
    TweenSequenceItem(tween: Tween(begin: .2, end: 1.0), weight: 2),
    TweenSequenceItem(tween: Tween(begin: 1.0, end: .45), weight: 2),
    TweenSequenceItem(tween: Tween(begin: .45, end: 1.35), weight: 3), // catches, flares
    TweenSequenceItem(tween: Tween(begin: 1.35, end: 1.0).chain(CurveTween(curve: Curves.easeOut)), weight: 9),
    TweenSequenceItem(tween: ConstantTween(1.0), weight: 40),
  ]).animate(_c);
  late final _sweep = _seg(.54, .72, Curves.easeInOut);
  late final _tagline = _seg(.76, .9);
  late final _exit = _seg(.92, 1, Curves.easeInCubic);

  @override
  void initState() {
    super.initState();
    HomeFeed.instance.warmUp();
    _c.forward().whenComplete(_goHome);
  }

  void _goHome() {
    if (_leaving || !mounted) return;
    _leaving = true;
    Navigator.of(context).pushReplacement(PageRouteBuilder(
      transitionDuration: const Duration(milliseconds: 650),
      // Who's watching? first, with two profiles or more (and asking on)
      pageBuilder: (_, _, _) => Profiles.askNow ? WhoIsWatchingPage(atStart: true, then: () => const AppShell()) : const AppShell(),
      transitionsBuilder: (_, a, _, child) {
        final t = CurvedAnimation(parent: a, curve: Curves.easeOutCubic);
        return FadeTransition(
          opacity: t,
          child: ScaleTransition(scale: Tween(begin: 1.03, end: 1.0).animate(t), child: child),
        );
      },
    ));
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final shortest = MediaQuery.sizeOf(context).shortestSide;
    final markSize = (shortest * .34).clamp(140.0, 240.0);
    final wordSize = (markSize * .24).clamp(30.0, 50.0);

    return Scaffold(
      backgroundColor: OnyzColors.bg,
      // A tap skips the intro; so does OK, Space or Back on a keyboard, a remote or a controller.
      body: CallbackShortcuts(
       bindings: {
         for (final key in [
           LogicalKeyboardKey.enter,
           LogicalKeyboardKey.numpadEnter,
           LogicalKeyboardKey.select,
           LogicalKeyboardKey.gameButtonA,
           LogicalKeyboardKey.space,
           LogicalKeyboardKey.escape,
           LogicalKeyboardKey.goBack,
           LogicalKeyboardKey.browserBack,
           LogicalKeyboardKey.gameButtonB,
         ])
           SingleActivator(key, includeRepeats: false): _goHome,
       },
       child: Focus(
        autofocus: true,
        skipTraversal: true, // it only listens for those keys: nothing to put a ring on
        child: GestureDetector(
        behavior: HitTestBehavior.opaque,
        onTap: _goHome,
        child: AnimatedBuilder(
          animation: _c,
          builder: (context, _) {
            final exit = _exit.value;
            return Opacity(
              opacity: 1 - exit,
              child: Transform.scale(
                scale: 1 + exit * .06,
                child: Center(
                  child: Column(mainAxisSize: MainAxisSize.min, children: [
                    Opacity(
                      opacity: _helm.value,
                      child: Transform.translate(
                        offset: Offset(0, 14 * (1 - _helm.value)),
                        child: _Helm(
                          size: markSize,
                          reveal: _reveal.value,
                          power: _power.value,
                          sweep: _sweep.value,
                        ),
                      ),
                    ),
                    SizedBox(height: markSize * .14),
                    _RisingWordmark(progress: _c.value, fontSize: wordSize),
                    const SizedBox(height: 14),
                    Opacity(
                      opacity: _tagline.value,
                      child: Transform.translate(
                        offset: Offset(0, 6 * (1 - _tagline.value)),
                        child: const _SpacedText('BY ONYZ STUDIO', spacing: 3.2),
                      ),
                    ),
                  ]),
                ),
              ),
            );
          },
        ),
      ),
       ),
      ),
    );
  }
}

/// OnyzTV panther emblem with amber aura glow and light sweep.
class _Helm extends StatelessWidget {
  const _Helm({required this.size, required this.reveal, required this.power, required this.sweep});
  final double size;
  final double reveal;
  final double power;
  final double sweep;

  @override
  Widget build(BuildContext context) {
    Widget emblem = ClipRRect(
      borderRadius: BorderRadius.circular(size * .22),
      child: Image.asset('assets/brand/onyztv_mark.png', width: size, height: size, fit: BoxFit.cover, filterQuality: FilterQuality.high),
    );
    if (sweep > 0 && sweep < 1) {
      emblem = ShaderMask(
        blendMode: BlendMode.srcATop,
        shaderCallback: (r) => LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: const [Color(0x00FFFFFF), Color(0x55FFFFFF), Color(0x00FFFFFF)],
          stops: const [.42, .5, .58],
          transform: _Shift(-r.width + sweep * r.width * 3),
        ).createShader(Offset.zero & r.size),
        child: emblem,
      );
    }
    return SizedBox.square(
      dimension: size,
      child: CustomPaint(
        painter: _PantherAuraPainter(reveal: reveal, power: power),
        child: emblem,
      ),
    );
  }
}

class _Shift extends GradientTransform {
  const _Shift(this.dx);
  final double dx;
  @override
  Matrix4 transform(Rect bounds, {TextDirection? textDirection}) => Matrix4.translationValues(dx, 0, 0);
}

class _PantherAuraPainter extends CustomPainter {
  _PantherAuraPainter({required this.reveal, required this.power});

  final double reveal;
  final double power;

  @override
  void paint(Canvas canvas, Size size) {
    if (reveal <= 0) return;
    final s = size.width / 512;
    final lit = (power * reveal).clamp(0.0, 1.0);
    final flare = (power - 1).clamp(0.0, 1.0);
    final center = Offset(256 * s, 256 * s);

    if (lit > .08) {
      canvas.drawCircle(
        center,
        290 * s,
        Paint()
          ..shader = ui.Gradient.radial(
            center,
            290 * s,
            [
              const Color(0xFFFF8A1A).withValues(alpha: .32 * lit + .22 * flare),
              const Color(0xFFFF8A1A).withValues(alpha: .09 * lit),
              const Color(0x00FF8A1A),
            ],
            [0, .48, 1],
          ),
      );
    }
  }

  @override
  bool shouldRepaint(_PantherAuraPainter old) => old.reveal != reveal || old.power != power;
}

class _RisingWordmark extends StatelessWidget {
  const _RisingWordmark({required this.progress, required this.fontSize});
  final double progress;
  final double fontSize;

  static const _letters = ['O', 'n', 'y', 'z', 'T', 'V'];

  @override
  Widget build(BuildContext context) => Row(mainAxisSize: MainAxisSize.min, children: [
        for (var i = 0; i < _letters.length; i++)
          Builder(builder: (_) {
            final start = .58 + i * .035;
            final t = Curves.easeOutCubic.transform(((progress - start) / .14).clamp(0.0, 1.0));
            final tv = i >= 4;
            return Opacity(
              opacity: t,
              child: Transform.translate(
                offset: Offset(0, fontSize * .45 * (1 - t)),
                child: Text(
                  _letters[i],
                  style: TextStyle(
                    fontSize: fontSize,
                    fontWeight: FontWeight.w800,
                    letterSpacing: -.5,
                    height: 1,
                    color: tv ? OnyzColors.accent : OnyzColors.text,
                    shadows: tv ? [Shadow(color: OnyzColors.accentHot.withValues(alpha: .5 * t), blurRadius: 20)] : null,
                  ),
                ),
              ),
            );
          }),
      ]);
}

/// Letter-spaced text that stays optically centred (Flutter adds the spacing after the last glyph too).
class _SpacedText extends StatelessWidget {
  const _SpacedText(this.text, {required this.spacing});
  final String text;
  final double spacing;

  @override
  Widget build(BuildContext context) => Padding(
        padding: EdgeInsets.only(left: spacing),
        child: Text(
          text,
          style: TextStyle(
            color: OnyzColors.textFaint,
            fontSize: 11.5,
            letterSpacing: spacing,
            fontWeight: FontWeight.w600,
          ),
        ),
      );
}

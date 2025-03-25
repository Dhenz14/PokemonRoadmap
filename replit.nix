{pkgs}: {
  deps = [
    pkgs.fontconfig
    pkgs.xorg.xorgserver
    pkgs.alsa-lib
    pkgs.glew
    pkgs.SDL2_ttf
    pkgs.SDL2_mixer
    pkgs.SDL2_image
    pkgs.SDL2
  ];
}

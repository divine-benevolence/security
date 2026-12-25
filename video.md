---
title: The Film
dek: "In March 2026 a popular Python package was poisoned for an afternoon and downloaded 119,000 times. The film tells how that happened, link by link, and shows four defences. Each one of them would have been enough."
wide: true
bodyclass: no-terms
ten: |
  A baker always gets flour from the same mill. One day somebody steals the mill's stamp and delivers bad flour in sacks with the right stamp on them. For two and a half hours nobody notices.

  What would have helped? Not using the newest sack straight away. Looking at each sack before opening it. And not leaving the stamp lying around. None of that is difficult. You only have to do it before.
try: "Invent a stamp for your family that proves that a message is genuine. How would somebody steal it? What would you change?"
src: [blender, pocket-tts, tts-voices, ffmpeg]
---
{% include video.html %}

## How it was made

The crates, the dominoes and the vault were modelled and rendered in Blender. Times and numbers are from the incident report of the Python Package Index, which is listed in the sources. The voice is synthetic: Pocket TTS by Kyutai, an open speech model that runs on an ordinary processor, with the timbre of Bill Boerst (public domain). A speech recognizer has listened to every scene and compared it with the script. The program that puts it all together is in [`tools/film`](https://github.com/divine-benevolence/security/tree/main/tools/film).

## The text

{% include transcript.html %}

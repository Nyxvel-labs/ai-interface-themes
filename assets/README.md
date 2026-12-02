# Artwork and provenance

The two wallpapers came directly from the data URLs in the supplied CSS files. Both retain their original framing and pixel dimensions.

| File | Dimensions | Bytes | Role |
| --- | ---: | ---: | --- |
| [nocturne.webp](nocturne.webp) | 3840 × 2161 | 954,212 | Original ChatGPT snow ridge and Milky Way. The ChatGPT installer embeds these exact bytes. |
| [event-horizon.webp](event-horizon.webp) | 3840 × 2160 | 726,434 | Gemini runtime derivative. Full resolution, lossy WebP at quality 92. |

The 6,340,626-byte lossless Gemini original (`3840 × 2160`) is available in the [initial release commit](https://github.com/Nyxvel-labs/ai-interface-themes/blob/bcf66956f3c2dd8b9273a5457545aa5f1d0118b1/assets/originals/event-horizon.webp).

## SHA-256

```text
52918b07881a792154db7a2b46561130092ce7f69a51ad45708acf20672cd83c  nocturne.webp
610151c7e95910aa1cc37cc4dfc454b2dc83b663fa8ac5d61d31f8dc17353969  originals/event-horizon.webp
f69295343a481ee5883eeed980d208fc2f6e11b9c3fe94bf3e838110458abf49  event-horizon.webp
```

## Gemini delivery encode

The derivative measured 42.96 dB RGB PSNR against the decoded source at the same dimensions. The denominator for the mean squared error includes all three channels and all pixels. Faint stars and gradients can still show local differences on a 4K display. The ordinary package build reads the checked-in bytes, so it needs no image encoder.

To reproduce the delivery encode, retrieve the source from Git history and use Pillow 13.0.0 with libwebp 1.6.0.

```sh
git show bcf66956f3c2dd8b9273a5457545aa5f1d0118b1:assets/originals/event-horizon.webp > event-horizon-original.webp
```

```python
from PIL import Image

with Image.open("event-horizon-original.webp") as original:
    original.save("assets/event-horizon.webp", format="WEBP", quality=92, method=6)
```

## Provenance and redistribution

The maintainer supplied the original design conversation and image records dated 1 December 2026. Nocturne was developed from a ChatGPT-generated four-concept preview, with the selected snow-mountain design refined in a subsequent generation. Event Horizon matches the custom blue-violet space artwork provided during the NYXVEL V5 theme iteration. The maintainer recalls the wallpapers being generated in ChatGPT and has approved public distribution in this project. The exact processing history of the final embedded WebP files is not fully documented.

The [OpenAI Terms of Use](https://openai.com/policies/terms-of-use/) describe ownership of outputs as between OpenAI and the user, subject to applicable law. This is not a guarantee of copyright protection or absence of third-party rights.

The MIT license covers software and documentation. The artwork is included for use with and redistribution of these themes, to the extent the maintainer has the relevant rights; no broader or exclusive copyright claim is made. No third-party stock artwork license is asserted.

Founder photos used by the site.

founder.jpg / founder.webp                Full portrait, 4:5 (960 x 1200). About page.
founder-720 / founder-480 (.jpg, .webp)   The same portrait at 720 x 900 and 480 x 600, so phones and normal
                                          laptops download less (srcset, components.portrait()). Home and About.
founder-avatar.jpg / founder-avatar.webp  192 x 192 square crop centred on the face, shown as a circle
                                          next to the headline. Crop box on founder.jpg: (240, 40, 900, 700).

If the portrait changes, regenerate the avatar with the same crop, and the 720 and 480 versions
(Pillow: resize with LANCZOS, JPEG quality 82, WebP quality 80).

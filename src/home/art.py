"""Illustrations for the GovTech Nepal directory pages. Plain inline SVG, drawn for this site (no stock art, no logos).

Palette is fixed (it sits on a light panel in both the light and the dark design):
blue 003893, sky 9DB8FF, tint E6EDFA, crimson DC143C, pink FCE4E9, green 0B6B3A / E3F4EA, gold F5A623 / FDF0D5, navy 0B1530.
"""

PEAK = '<path d="M8 118 52 62l18 22 30-36 46 70" stroke="#C9D6F5" stroke-width="2"/><circle cx="206" cy="30" r="11" fill="#DC143C"/>'


def _svg(inner, vb="0 0 240 160"):
    return (f'<svg viewBox="{vb}" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
            f'{inner}</svg>')


ART = {
    # a browser window with office tiles
    "websites": _svg(PEAK +
        '<rect x="34" y="34" width="172" height="110" rx="12" fill="#fff" stroke="#C9D6F5" stroke-width="1.5"/>'
        '<path d="M34 58h172" stroke="#C9D6F5" stroke-width="1.5"/>'
        '<circle cx="48" cy="46" r="3" fill="#DC143C"/><circle cx="58" cy="46" r="3" fill="#F5A623"/><circle cx="68" cy="46" r="3" fill="#0B6B3A"/>'
        '<rect x="82" y="40" width="110" height="12" rx="6" fill="#E6EDFA"/>'
        '<rect x="46" y="70" width="44" height="40" rx="8" fill="#E6EDFA"/>'
        '<g stroke="#003893" stroke-width="2"><path d="M56 88l12-8 12 8"/><path d="M59 89v11M68 89v11M77 89v11M56 102h24"/></g>'
        '<rect x="98" y="70" width="44" height="40" rx="8" fill="#FCE4E9"/>'
        '<g stroke="#DC143C" stroke-width="2"><path d="M120 104s-9-8-9-15a9 9 0 0 1 18 0c0 7-9 15-9 15z"/><circle cx="120" cy="89" r="3"/></g>'
        '<rect x="150" y="70" width="44" height="40" rx="8" fill="#E3F4EA"/>'
        '<g stroke="#0B6B3A" stroke-width="2"><path d="M172 78l10 4v7c0 6-4 10-10 12-6-2-10-6-10-12v-7z"/><path d="M168 90l3 3 5-6"/></g>'
        '<path d="M46 122h70" stroke="#0B1530" stroke-width="3"/><path d="M46 132h104" stroke="#9DB8FF" stroke-width="3"/>'),
    # an organisation chart
    "organisations": _svg(PEAK +
        '<path d="M120 62v20M62 104V88h116v16M120 82v22" stroke="#9DB8FF" stroke-width="2"/>'
        '<rect x="92" y="26" width="56" height="38" rx="10" fill="#003893"/>'
        '<g stroke="#fff" stroke-width="2"><rect x="112" y="37" width="16" height="16" rx="3"/><path d="M116 33v4M124 33v4M116 53v4M124 53v4M108 41h4M108 49h4M128 41h4M128 49h4"/></g>'
        '<rect x="36" y="104" width="52" height="36" rx="9" fill="#fff" stroke="#C9D6F5" stroke-width="1.5"/>'
        '<rect x="94" y="104" width="52" height="36" rx="9" fill="#fff" stroke="#C9D6F5" stroke-width="1.5"/>'
        '<rect x="152" y="104" width="52" height="36" rx="9" fill="#fff" stroke="#C9D6F5" stroke-width="1.5"/>'
        '<circle cx="50" cy="118" r="5" fill="#DC143C"/><path d="M60 116h18M60 124h12" stroke="#0B1530" stroke-width="2.5"/><path d="M46 132h30" stroke="#9DB8FF" stroke-width="2.5"/>'
        '<circle cx="108" cy="118" r="5" fill="#F5A623"/><path d="M118 116h18M118 124h12" stroke="#0B1530" stroke-width="2.5"/><path d="M104 132h30" stroke="#9DB8FF" stroke-width="2.5"/>'
        '<circle cx="166" cy="118" r="5" fill="#0B6B3A"/><path d="M176 116h18M176 124h12" stroke="#0B1530" stroke-width="2.5"/><path d="M162 132h30" stroke="#9DB8FF" stroke-width="2.5"/>'),
    # a phone with service tiles
    "initiatives": _svg(PEAK +
        '<rect x="86" y="16" width="68" height="130" rx="14" fill="#fff" stroke="#003893" stroke-width="2.2"/>'
        '<path d="M110 26h20" stroke="#C9D6F5" stroke-width="3"/>'
        '<rect x="96" y="40" width="22" height="22" rx="6" fill="#E6EDFA"/><rect x="122" y="40" width="22" height="22" rx="6" fill="#FCE4E9"/>'
        '<rect x="96" y="66" width="22" height="22" rx="6" fill="#E3F4EA"/><rect x="122" y="66" width="22" height="22" rx="6" fill="#FDF0D5"/>'
        '<path d="M102 51l3.500 3.500 6.500-7" stroke="#003893" stroke-width="2"/><path d="M129 46h8M129 51h8M129 56h5" stroke="#DC143C" stroke-width="2"/>'
        '<circle cx="107" cy="77" r="5" stroke="#0B6B3A" stroke-width="2"/><path d="M129 82l4-8 4 5 3-3" stroke="#8A5200" stroke-width="2"/>'
        '<path d="M98 100h44" stroke="#0B1530" stroke-width="3"/><path d="M98 110h30" stroke="#9DB8FF" stroke-width="3"/>'
        '<rect x="98" y="120" width="44" height="14" rx="7" fill="#003893"/>'
        '<rect x="24" y="58" width="50" height="34" rx="9" fill="#fff" stroke="#C9D6F5" stroke-width="1.5"/>'
        '<circle cx="38" cy="75" r="6" fill="#E3F4EA"/><path d="M35 75l2.500 2.500 4-4.500" stroke="#0B6B3A" stroke-width="2"/><path d="M50 71h16M50 79h10" stroke="#0B1530" stroke-width="2.5"/>'
        '<rect x="166" y="84" width="50" height="34" rx="9" fill="#fff" stroke="#C9D6F5" stroke-width="1.5"/>'
        '<circle cx="180" cy="101" r="6" fill="#FCE4E9"/><path d="M180 98v4M180 104.500v.500" stroke="#DC143C" stroke-width="2"/><path d="M192 97h16M192 105h10" stroke="#0B1530" stroke-width="2.5"/>'),
    # stacked documents with a seal
    "policies": _svg(PEAK +
        '<rect x="62" y="30" width="96" height="116" rx="10" fill="#E6EDFA" stroke="#C9D6F5" stroke-width="1.5" transform="rotate(-7 110 88)"/>'
        '<rect x="76" y="22" width="96" height="120" rx="10" fill="#fff" stroke="#003893" stroke-width="2.2"/>'
        '<path d="M90 44h44" stroke="#003893" stroke-width="4"/>'
        '<path d="M90 60h68M90 72h68M90 84h52M90 96h60" stroke="#9DB8FF" stroke-width="3"/>'
        '<path d="M90 116h30" stroke="#0B1530" stroke-width="3"/>'
        '<circle cx="152" cy="118" r="17" fill="#DC143C"/><path d="M144 118l6 6 10-11" stroke="#fff" stroke-width="3"/>'
        '<path d="M142 132l-4 16 14-7 14 7-4-16" fill="#DC143C"/>'
        '<path d="M34 96c0-8 6-14 14-14M34 110c0-8 6-14 14-14" stroke="#F5A623" stroke-width="2.500"/>'),
    # a spotlight on a star
    "highlighted": _svg(PEAK +
        '<path d="M70 12 28 132h80z" fill="#FDF0D5" opacity=".9"/><path d="M170 12l42 120h-80z" fill="#E6EDFA" opacity=".9"/>'
        '<rect x="58" y="124" width="124" height="20" rx="8" fill="#003893"/><rect x="78" y="112" width="84" height="14" rx="6" fill="#9DB8FF"/>'
        '<path d="M120 34l12.500 25.500 28 4-20.300 19.800 4.800 28-25-13.200-25 13.200 4.800-28L79.500 63.500l28-4z" fill="#DC143C"/>'
        '<path d="M120 50l7 14.500 16 2.300-11.500 11.200 2.700 16-14.200-7.500-14.200 7.500 2.700-16-11.500-11.200 16-2.300z" fill="#fff" opacity=".25"/>'
        '<circle cx="42" cy="34" r="4" fill="#F5A623"/><circle cx="198" cy="64" r="3" fill="#003893"/><circle cx="28" cy="70" r="3" fill="#9DB8FF"/>'),
    # a bar chart with a coin
    "budget": _svg(PEAK +
        '<rect x="30" y="22" width="180" height="124" rx="12" fill="#fff" stroke="#C9D6F5" stroke-width="1.5"/>'
        '<path d="M48 126h144" stroke="#0B1530" stroke-width="2.500"/>'
        '<path d="M48 104h144M48 82h144M48 60h144" stroke="#E6EDFA" stroke-width="1.5"/>'
        '<rect x="62" y="44" width="30" height="82" rx="5" fill="#003893"/>'
        '<rect x="106" y="71" width="30" height="55" rx="5" fill="#9DB8FF"/>'
        '<rect x="150" y="119" width="30" height="7" rx="3" fill="#DC143C"/>'
        '<circle cx="186" cy="52" r="20" fill="#FDF0D5" stroke="#F5A623" stroke-width="2.500"/>'
        '<circle cx="186" cy="52" r="11" stroke="#F5A623" stroke-width="2"/><path d="M186 46v12M182 49h8M182 55h8" stroke="#8A5200" stroke-width="2"/>'),
    # a code window with a branch graph
    "open-source": _svg(PEAK +
        '<rect x="28" y="30" width="184" height="112" rx="12" fill="#0B1530"/>'
        '<circle cx="44" cy="44" r="3" fill="#DC143C"/><circle cx="54" cy="44" r="3" fill="#F5A623"/><circle cx="64" cy="44" r="3" fill="#7FE0A8"/>'
        '<path d="M58 78 44 92l14 14M84 78l14 14-14 14" stroke="#9DB8FF" stroke-width="3.500"/><path d="M76 72 66 112" stroke="#FF6F87" stroke-width="3.500"/>'
        '<path d="M124 66v60M124 82c0 12 30 6 30 22v4M124 100c0 10 56 2 56-22" stroke="#7FE0A8" stroke-width="2.500"/>'
        '<circle cx="124" cy="66" r="6" fill="#7FE0A8"/><circle cx="124" cy="126" r="6" fill="#7FE0A8"/>'
        '<circle cx="154" cy="112" r="6" fill="#FF6F87"/><circle cx="180" cy="76" r="6" fill="#F5A623"/>'),
    # people with a plus and a speech bubble
    "get-involved": _svg(PEAK +
        '<circle cx="84" cy="70" r="16" fill="#003893"/><path d="M54 132c0-18 13-30 30-30s30 12 30 30z" fill="#003893"/>'
        '<circle cx="140" cy="78" r="14" fill="#9DB8FF"/><path d="M114 132c0-16 11-26 26-26s26 10 26 26z" fill="#9DB8FF"/>'
        '<circle cx="42" cy="88" r="11" fill="#E6EDFA" stroke="#C9D6F5" stroke-width="1.5"/><path d="M22 132c0-12 8-20 20-20 6 0 11 2 15 6" fill="#E6EDFA"/>'
        '<rect x="150" y="18" width="62" height="40" rx="12" fill="#fff" stroke="#DC143C" stroke-width="2.200"/><path d="M168 58l-4 12 16-12" fill="#fff" stroke="#DC143C" stroke-width="2.200"/>'
        '<path d="M164 32h34M164 42h22" stroke="#DC143C" stroke-width="3"/>'
        '<circle cx="190" cy="112" r="17" fill="#DC143C"/><path d="M190 103v18M181 112h18" stroke="#fff" stroke-width="3.500"/>'),
    # project thumbnails
    "flood": _svg(
        '<rect width="240" height="120" fill="#E6EDFA"/>'
        '<path d="M0 62 46 22l26 24 34-34 44 42 30-22 60 46v42H0z" fill="#C9D6F5"/>'
        '<path d="M0 84c20-10 40-10 60 0s40 10 60 0 40-10 60 0 40 10 60 0v36H0z" fill="#003893"/>'
        '<path d="M0 98c20-8 40-8 60 0s40 8 60 0 40-8 60 0 40 8 60 0v22H0z" fill="#9DB8FF"/>'
        '<rect x="150" y="16" width="74" height="42" rx="9" fill="#fff"/><path d="M172 26 160 48h24z" fill="#DC143C"/><path d="M172 34v6M172 43.500v.500" stroke="#fff" stroke-width="2.200"/>'
        '<path d="M192 32h22M192 40h16M192 48h20" stroke="#0B1530" stroke-width="2.500"/>', "0 0 240 120"),
    "bijak": '''<svg viewBox="0 0 240 120" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect width="240" height="120" fill="#E7F4EC"/><path d="M0 96l40-34 26 20 34-40 36 30 30-22 74 46v24H0z" fill="#D3EBDC"/><path d="M62 14h70a6 6 0 0 1 6 6v86l-10-6-10 6-10-6-10 6-10-6-10 6-10-6-12 6V20a6 6 0 0 1 6-6z" fill="#fff" stroke="#0B6B3A" stroke-width="2.2"/><path d="M72 30h34M72 44h50M72 56h50M72 68h30" stroke="#0B1530" stroke-width="2.6"/><path d="M110 68h12" stroke="#DC143C" stroke-width="2.6"/><path d="M72 82h50" stroke="#9DB8FF" stroke-width="2.6"/><rect x="150" y="26" width="72" height="30" rx="10" fill="#fff"/><text x="186" y="46" text-anchor="middle" font-family="Inter,Mukta,sans-serif" font-weight="700" font-size="15" fill="#0B6B3A">13% VAT</text><circle cx="186" cy="84" r="17" fill="#0B6B3A"/><path d="m178 84 6 6 11-12" stroke="#fff" stroke-width="3"/></svg>''',
    "neptype": '<svg viewBox="0 0 240 120" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect width="240" height="120" fill="#E6EDFB"/><rect x="22" y="18" width="196" height="40" rx="10" fill="#fff" stroke="#003893" stroke-width="2"/><text x="36" y="45" font-family="Inter,Mukta,sans-serif" font-weight="600" font-size="17" fill="#4A5468">namaste</text><path d="M112 38h18m-6-6 6 6-6 6" stroke="#DC143C" stroke-width="2.4"/><text x="142" y="46" font-family="Mukta,Khand,sans-serif" font-weight="700" font-size="20" fill="#003893">नमस्ते</text><g fill="#fff" stroke="#9DB8FF" stroke-width="1.6"><rect x="30" y="70" width="20" height="16" rx="4"/><rect x="56" y="70" width="20" height="16" rx="4"/><rect x="82" y="70" width="20" height="16" rx="4"/><rect x="134" y="70" width="20" height="16" rx="4"/><rect x="160" y="70" width="20" height="16" rx="4"/><rect x="186" y="70" width="24" height="16" rx="4"/><rect x="44" y="92" width="20" height="16" rx="4"/><rect x="70" y="92" width="96" height="16" rx="4"/><rect x="172" y="92" width="24" height="16" rx="4"/></g><rect x="108" y="70" width="20" height="16" rx="4" fill="#003893"/><text x="118" y="82.5" text-anchor="middle" font-family="Mukta,sans-serif" font-weight="700" font-size="11" fill="#fff">न</text></svg>',
    "gati": _svg(
        '<rect width="240" height="120" fill="#FCE4E9"/>'
        '<circle cx="78" cy="60" r="44" stroke="#F4B6C2" stroke-width="2"/><circle cx="78" cy="60" r="30" stroke="#EE8FA2" stroke-width="2"/>'
        '<circle cx="78" cy="60" r="17" fill="#DC143C"/>'
        '<g stroke="#fff" stroke-width="2.200"><path d="M70 66v-7a8 8 0 0 1 16 0v7l2.500 3h-21z"/><path d="M76 72a2.500 2.500 0 0 0 5 0"/></g>'
        '<rect x="134" y="22" width="88" height="22" rx="8" fill="#fff"/><circle cx="146" cy="33" r="4" fill="#0B6B3A"/><path d="M156 33h54" stroke="#0B1530" stroke-width="2.500"/>'
        '<rect x="134" y="50" width="88" height="22" rx="8" fill="#fff"/><circle cx="146" cy="61" r="4" fill="#F5A623"/><path d="M156 61h40" stroke="#0B1530" stroke-width="2.500"/>'
        '<rect x="134" y="78" width="88" height="22" rx="8" fill="#fff"/><circle cx="146" cy="89" r="4" fill="#003893"/><path d="M156 89h48" stroke="#0B1530" stroke-width="2.500"/>', "0 0 240 120"),
}
ART = {k: v.replace(".500", ".5").replace(".200", ".2").replace(".300", ".3").replace(".800", ".8") for k, v in ART.items()}

HERO = ('<svg viewBox="0 0 380 290" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
        '<path d="M30 150 118 44l34 40 58-66 96 138" stroke="#3D5FB5" stroke-width="2.4"/>'
        '<path d="M210 18l-13 28 15-7 13 11" stroke="#3D5FB5" stroke-width="2.4"/>'
        '<circle cx="322" cy="40" r="16" fill="#DC143C"/>'
        '<rect x="52" y="74" width="270" height="190" rx="18" fill="#fff" stroke="#D5DDEE" stroke-width="1.5"/>'
        '<rect x="70" y="92" width="234" height="34" rx="17" fill="#fff" stroke="#003893" stroke-width="2.2"/>'
        '<circle cx="90" cy="108" r="6" stroke="#003893" stroke-width="2.2"/><path d="M94.5 112.5 99 117" stroke="#003893" stroke-width="2.2"/>'
        '<path d="M110 109h82" stroke="#9DB8FF" stroke-width="3"/>'
        '<rect x="70" y="140" width="34" height="34" rx="9" fill="#E6EDFA"/>'
        '<g stroke="#003893" stroke-width="2"><path d="M78 155l9-6 9 6"/><path d="M80.5 156v9M87 156v9M93.5 156v9M78 166.5h18"/></g>'
        '<path d="M116 150h96" stroke="#0B1530" stroke-width="3"/><path d="M116 163h62" stroke="#9DB8FF" stroke-width="3"/>'
        '<rect x="262" y="148" width="42" height="18" rx="9" fill="#E3F4EA"/><path d="M276 157l4 4 8-8" stroke="#0B6B3A" stroke-width="2.2"/>'
        '<rect x="70" y="182" width="34" height="34" rx="9" fill="#FCE4E9"/>'
        '<g stroke="#DC143C" stroke-width="2"><path d="M80 190h10l5 5v13H80z"/><path d="M84 199h7M84 203.5h7"/></g>'
        '<path d="M116 192h78" stroke="#0B1530" stroke-width="3"/><path d="M116 205h104" stroke="#9DB8FF" stroke-width="3"/>'
        '<rect x="262" y="190" width="42" height="18" rx="9" fill="#E3F4EA"/><path d="M276 199l4 4 8-8" stroke="#0B6B3A" stroke-width="2.2"/>'
        '<rect x="70" y="224" width="34" height="26" rx="9" fill="#E6EDFA"/>'
        '<g stroke="#003893" stroke-width="2"><path d="M83 232l-5 5 5 5M91 232l5 5-5 5"/></g>'
        '<path d="M116 233h110" stroke="#0B1530" stroke-width="3"/><path d="M116 245h54" stroke="#9DB8FF" stroke-width="3"/>'
        '</svg>')

# Farm, founder and document update — review status

## Prepared

- Homepage title built around the actual exterior photograph, not a stock factory or generated scene.
- Founder profile and a separately drafted personal message for Uttam’s approval.
- The original bicycle in the heritage section.
- Filterable gallery of original facility, testing and production photographs.
- Accessible native image/document dialog with close button and Escape support.
- Both owner-confirmed public telephone numbers.
- Source-specific document cards: GST extract, historical FSSAI certificate, trademark filing letter and private laboratory report.

## Blocked: original image import

The device execution environment changed while the original files were being prepared. Shell operations now fail with:
`invalid sandbox permission path: 'file:///workspace' is invalid on 'windows'`.

No original image bytes were imported. Do not merge/deploy this branch until all 19 manifest assets are present. The supplied images remain in the conversation/Library. The original approved brand logo already exists on main.

After reconnecting the device workspace, import the exact originals (without retouching) into `public/assets/farm/` using `scripts/import_farm_photos.py`. Run the existing tests, then verify desktop/mobile layout, gallery filters, document viewing, phone links and image loading.

The previously supplied full-page concept banner is intentionally excluded: it uses an older brand spelling, an EST. 1997 headline, a 200 kg/day capacity and other claims that do not match the accepted project facts. Current website facts remain family roots since 1997, formal establishment 2026, paneer capacity up to 500 kg/day, and paneer/ghee current products.

## Document context

- Uploaded FSSAI certificate: validity shown through 13 February 2023. Current renewal not supplied.
- GST extract: shown GSTIN 19BNRPG3021J1ZV, not a live-status verification.
- Trademark correspondence: application 6570312, class 29; filing letter, not grant.
- Prodcontrol report: private sample-specific laboratory report, not a government certificate or a blanket production guarantee.
- Photographed milk-analyser readings are individual sample readings, not a guaranteed product specification.

No certification badge or current-licence claim has been added.

## Contact and wording

Both telephone numbers were confirmed by Sujit: 9732591292 and 9679905024.
The conflicting postal PINs (741316 on the sign and 713519 on the older letter) still require confirmation, so neither is added as the current PIN.
The public founder story stays factual. Personal first-person founder text remains a review draft.

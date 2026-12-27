# Uploaded material used in the redesign

All 20 images uploaded on December 26 were opened and reviewed. The approved logo already present in `public/assets/approved-logo.jpg` was retained intact. No substitute factory, founder or bicycle image was generated.

| Uploaded filename | Content | Use |
| --- | --- | --- |
| D24D4AB3-915B-4054-9FD1-4E1BA5E61C09.webp | Milk-testing workspace | Interactive gallery |
| 0BB3D390-37E1-4F50-AE4D-737D51169E62.webp | Paneer vats | Interactive gallery |
| C92DF229-5E01-4A6C-9B61-6EEFCFD2B865.webp | Milk pasteuriser | Interactive gallery |
| 1A1D6966-2270-417F-AF54-ABDCECCE6C2F.webp | Processing line | Interactive gallery |
| 39163E10-1974-4F48-8C83-BEC4705AA0E9.webp | Milk storage tank | Interactive gallery |
| 629AFF18-8B1B-4717-A43B-679C809072C2.webp | Milk analyser reading | Interactive gallery; reading limited to photographed sample |
| 4073B24E-51AC-4C38-9CB4-5E7CDC8BD48E.webp | pH-testing instruments | Interactive gallery |
| 4107DC20-6A16-4ED5-B13C-2E246036BC7E.webp | Milk analyser | Interactive gallery |
| 26569D83-EC48-4F46-B59F-EBDE64AA16BF.webp | Curds draining in cloth | Main Malai Paneer product image and gallery |
| F2DEA102-F9A2-4A70-B0A6-30B8E7AF00FE.webp | Inside a vat | Interactive gallery |
| 8AB266FC-3D97-41B6-99AF-E3CE4DE99831.webp | Team making paneer | Lead gallery photograph |
| D0B15F5A-2609-42BC-BDE3-CA01FEB33E79.webp | Owner-supplied founder portrait | Founder feature and hero introduction |
| ADC410BD-1087-4B29-918F-E1993074ADCC.webp | Earlier homepage mockup | Design reference; corrected capacity to 500 kg/day, retained EST. 2026 and excluded future curd product |
| 67CF3F42-E6C3-4C53-AB0F-DFC2C5F37275.webp | Actual building and sign | Main homepage photograph and gallery |
| BEAE008B-A44F-4767-B865-F81D6024D172.webp | Building, vehicles and containers | Interactive gallery |
| 9203FEF8-B28B-4CC7-A906-3796C9D85743.webp | Original bicycle | Heritage story |
| 603B3E6A-FD82-4C54-8408-84894D6D3A1B.webp | FSSAI certificate | Public factual summary: issued 14 February 2022, validity through 13 February 2023; current renewal not evidenced |
| 1F8C0D4A-69B6-4DD0-96DA-67CC1DA43D76.webp | Trademark application letter | Public factual summary: application letter dated 13 August 2024, Class 29 |
| 7ABF6DAD-A879-4BD5-8CAD-B2460022926C.webp | Paneer sample laboratory report | Public factual summary, findings restricted to submitted sample |
| EF7871D8-6BB8-41DF-A8F2-E199772A0650.png | GST REG-06 photograph | Public factual summary; active registration not independently checked |

Original document scans and Library identity metadata are retained under ignored `work-assets/`, outside the public web root. They are not included in public source control. The website presents document summaries and an email link for current business documentation.

The founder section describes the supplied family history in third person. It does not fabricate a personal quotation from Uttam. Product quantities and prices are confirmed on enquiry; the approved logo's product illustrations are described as brand artwork.

The owner’s corrected permanent business phone and WhatsApp number is +91 9679905024. Use this number consistently in every website contact location. The conflicting PIN codes remain omitted pending a single confirmed current postal address. The map link searches the area rather than claiming a verified farm pin.

## Verification

- Local Python HTTP server returned 200 for the homepage.
- All 13 Python integration tests and 10 Worker tests passed.
- Browser review covered desktop and 390-pixel mobile layouts, Bengali switching, gallery filters, enlarged photographs, next/previous controls, mobile navigation and product preselection in the enquiry form.
- No horizontal overflow was found at the tested mobile width.
- Email-provider tests are mocked. Real email delivery and public hosting require the existing deployment configuration and credentials.

# todo

## MVP

- ~~error handling~~
- ~~maybe some print lines to indidicate the state of the process/pdf gen~~
- ~~use seperate jinja environments for each page/section~~
- ~~data validity check in extract data~~
- ~~how to fetch data from websites?~~
- ~~agency + agent info~~
- ~~font selector~~
- ~~color scheme selector~~
- ~~Hero page 1.~~
- ~~Visual details 2. (property description, embed/static map, banner for CTA with brand color; keep in mind dark/light theme text contrast, divider lines)~~
- ~~Image file compression uploaded by the user~~
- ~~Image compression from pulled link/API~~
- ~~overwrite to add pictures, location, title, description manually instead of link or not???~~
- ~~localstorage for contact info~~
- ~~test/fix reely platform links~~
- ~~small watermark for demo brochures~~
- also see `Deployment`

## V1

- architecture for different templates, e.g. template 1, template 2 etc. dynamically
- user authorization
- emnbed fonts locally or inline (now they are loaded via google fonts API online)
- paywall based on usage limits
- add more templates
- dashboard: rendered pdfs
- file and input sanitization
- multi-language support
- share WhatsApp, email etc.
- WhatsApp QR code
- upload pdf with branding info: font, colors etc.
- upload brochure/listing info pdf, use this info to make a nicer one

## Nice to have

- interior image classification using CLIP? To determine which images to later on use and label them accordingly.
- image ranking using NIMA
- calculate travel time from km to minutes in distances page
- visual editor to edit pdf output (WYSIWYG)
- PDF compression when needed
- ~~Refactor/split up main and other sources properly~~

## Refactor
- ~~Hero image selection before passing in render_full_brochure func~~

## Deployment

- docker image + needed packages
- what is needed for homebrew or othert related packages?
- ~~readme.md~~
- pull google fonts via script while calling npm install (or docker?)
- ~~clean up poetry install list~~
- (Google) API restrictions
- ~~update init.py in render_pages or ditch content in there?~~

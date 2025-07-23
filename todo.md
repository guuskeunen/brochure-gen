# todo

## MVP

- ~~error handling~~
- ~~maybe some print lines to indidicate the state of the process/pdf gen~~
- ~~use seperate jinja environments for each page/section~~
- ~~data validity check in extract data~~
- how to fetch data from websites?
- ~~agency + agent info~~
- font selector
- color scheme selector
- Hero page 1.
- Visual details 2.
- File image compression max. 2MB
- also see `Deployment`

## V1

- ~~architecture for different templates, e.g. template 1, template 2 etc.~~
project-root/
└── src/
    ├── main.py                  # entry point (renders PDF)
    ├── templates/
    │   └── intro/
    │       ├── style_1.html.j2
    │       ├── style_2.html.j2
    │       └── style_3.html.j2
    ├── render_pages/
    │   ├── __init__.py
    │   ├── utils.py             # get_fresh_env(), render_page()
    │   ├── styles.py            # optional: global style registry
    │
    │   └── intro/
    │       ├── render.py        # render_intro_page(style, ...)
    │       └── schema.py        # optional: validation for input
    └── assets/                  # optional: images, icons
- user authorization
- paywall based on usage limits
- add more templates
- dashboard: rendered pdfs
- file and input sanitization
- multi-language support
- share WhatsApp, email etc.
- WhatsApp QR code
- overwrite to add pictures, location, title, description manually instead of link
- upload pdf with branding info: font, colors etc.
- upload brochure/listing info pdf, use this info to make a nicer one

## Nice to have

- interior image classification using CLIP?
- interior page could go together with facility page (keep separate for now)
- calculate travel time from km to minutes in distances page
- visual editor to edit pdf output

## Deployment

- docker image + needed packages
- readme.md
- pull google fonts via script while calling npm install (or docker?)
- clean up poetry install list
- update init.py in render_pages or ditch content in there?

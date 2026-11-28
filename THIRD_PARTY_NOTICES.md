# Third-party attribution

This project is a new, source-only distribution of a local reader workflow.
It is not an official Tencent product.

## wechat-chatlog-export-mac

- Upstream: https://github.com/liuhuipingliuhuiping383537-coder/wechat-chatlog-export-mac
- Inspected upstream revision: `75ec0b0b3d44f3e6cf8320dce7f43f24e9f82924`
- Copyright (c) 2026 liuhuipingliuhuiping383537-coder
- License: MIT, reproduced in `tools/upstream/LICENSE`.
- Adapted files: `tools/upstream/auto_attach_hook.py`, `derive_all.py`,
  `extract_salts.py`, and `wxconf.py`.
- The authenticated page layout and initial capture workflow informed
  `wechat_local_reader/core.py` and `tools/prepare_debug_copy.py`.

Local adaptations use explicit account selection, an external private data root,
an exact target executable check, reduced diagnostic output, atomic derived
files, verified committed WAL frames, versioned snapshots, bounded queries,
and a read-only MCP stdio interface. No upstream Git history is redistributed.

Other repositories investigated during development are not bundled, linked at
runtime, or claimed as the basis of this implementation. In particular, no
`wcctl`, WechatVibe or WeChat History AI Bridge code is included.

## Runtime dependencies

Installed separately from the Python package index, not vendored:

- PyCryptodome — https://www.pycryptodome.org/ — BSD/public-domain components.
- python-zstandard — https://github.com/indygreg/python-zstandard — BSD-3-Clause.
- Optional Frida — https://frida.re/ — wxWindows Library Licence 3.1.

Consult each installed package for the authoritative component licenses.

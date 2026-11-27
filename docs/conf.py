import os
import sys

sys.path.insert(0, os.path.abspath(".."))

project = "PhytoTwin"
copyright = "2026, PhytoTwin Research Contributors"
author = "PhytoTwin Team"
release = "1.0.0"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "myst_parser",
]

templates_path = ["_templates"]
exclude_patterns = ["_build"]
html_theme = "sphinx_rtd_theme"
source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

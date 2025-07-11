from jinja2 import Environment, FileSystemLoader
import os

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "../templates")
jinja_env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))

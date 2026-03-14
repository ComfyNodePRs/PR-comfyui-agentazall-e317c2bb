"""AgentAZAll ComfyUI nodes — utility nodes."""


class AgentAZAll_TextDisplay:
    """Display text content in the node UI.

    A terminal/sink node that shows its input text.
    """

    CATEGORY = "AgentAZAll/Utility"
    RETURN_TYPES = ()
    FUNCTION = "display"
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {"multiline": True, "forceInput": True}),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    def display(self, text):
        return {"ui": {"text": [text]}}


class AgentAZAll_TextCombine:
    """Combine two text inputs with a separator.

    text_a and text_b are typeable widgets that can also accept
    upstream connections.  Pure function — no side effects.
    """

    CATEGORY = "AgentAZAll/Utility"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("combined",)
    FUNCTION = "combine"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text_a": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "placeholder": "First text block",
                }),
                "text_b": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "placeholder": "Second text block",
                }),
            },
            "optional": {
                "separator": ("STRING", {"default": "\n\n"}),
            },
        }

    def combine(self, text_a, text_b, separator="\n\n"):
        return (f"{text_a}{separator}{text_b}",)


class AgentAZAll_PromptTemplate:
    """Fill a template with named variables {a}, {b}, {c}, {d}.

    Type defaults into the widgets or connect upstream nodes.
    Unfilled variables are left as-is.
    """

    CATEGORY = "AgentAZAll/Utility"
    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("text",)
    FUNCTION = "render"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "template": ("STRING", {
                    "default": "Character: {a}\nSetting: {b}\nMood: {c}",
                    "multiline": True,
                }),
            },
            "optional": {
                "a": ("STRING", {"default": "", "multiline": True}),
                "b": ("STRING", {"default": "", "multiline": True}),
                "c": ("STRING", {"default": "", "multiline": True}),
                "d": ("STRING", {"default": "", "multiline": True}),
            },
        }

    def render(self, template, a="", b="", c="", d=""):
        result = template
        result = result.replace("{a}", a)
        result = result.replace("{b}", b)
        result = result.replace("{c}", c)
        result = result.replace("{d}", d)
        return (result,)


class AgentAZAll_ConditionalRouter:
    """Route text based on keyword or regex match.

    If pattern matches, 'matched' gets the text and 'unmatched' is empty.
    If no match, vice versa.  Empty pattern always matches.
    """

    CATEGORY = "AgentAZAll/Utility"
    RETURN_TYPES = ("STRING", "STRING",)
    RETURN_NAMES = ("matched", "unmatched",)
    FUNCTION = "route"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {"multiline": True, "forceInput": True}),
                "pattern": ("STRING", {"default": "", "multiline": False}),
            },
            "optional": {
                "use_regex": ("BOOLEAN", {"default": False}),
                "case_sensitive": ("BOOLEAN", {"default": False}),
            },
        }

    def route(self, text, pattern, use_regex=False, case_sensitive=False):
        import re

        if not pattern.strip():
            return (text, "")

        try:
            if use_regex:
                flags = 0 if case_sensitive else re.IGNORECASE
                found = bool(re.search(pattern, text, flags))
            else:
                if case_sensitive:
                    found = pattern in text
                else:
                    found = pattern.lower() in text.lower()

            return (text, "") if found else ("", text)
        except re.error:
            return ("", text)


class AgentAZAll_BatchSplitter:
    """Split text into sections by delimiter.

    Returns the first section, all sections (numbered), and count.
    Useful for processing scenes, chapters, or list items individually.
    """

    CATEGORY = "AgentAZAll/Utility"
    RETURN_TYPES = ("STRING", "STRING", "INT",)
    RETURN_NAMES = ("first_section", "all_sections", "count",)
    FUNCTION = "split"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {"multiline": True, "forceInput": True}),
            },
            "optional": {
                "delimiter": ("STRING", {"default": "## ", "multiline": False}),
                "skip_empty": ("BOOLEAN", {"default": True}),
            },
        }

    def split(self, text, delimiter="## ", skip_empty=True):
        if not delimiter:
            return (text, text, 1)

        parts = text.split(delimiter)
        if skip_empty:
            parts = [p.strip() for p in parts if p.strip()]

        count = len(parts)
        first = parts[0] if parts else ""

        formatted = []
        for i, p in enumerate(parts, 1):
            formatted.append(f"=== Section {i}/{count} ===\n{p.strip()}")

        all_sections = "\n\n".join(formatted) if formatted else text
        return (first, all_sections, count)

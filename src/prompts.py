"""
Prompt templates for each repurposed output format.

Design principle: each format gets its own SYSTEM prompt (defines the
task + constraints + output rules) so formats can be regenerated
independently without re-prompting for everything at once. The TONE is
injected as a variable so one template supports multiple tones instead
of duplicating templates per tone.
"""

from dataclasses import dataclass
from enum import Enum


class Tone(str, Enum):
    PROFESSIONAL = "professional"
    CASUAL = "casual"
    WITTY = "witty"


TONE_DESCRIPTIONS = {
    Tone.PROFESSIONAL: "formal, polished, confident, no slang or emojis",
    Tone.CASUAL: "relaxed, conversational, friendly, light use of emojis",
    Tone.WITTY: "clever, punchy, a bit playful, uses humor without being silly",
}


@dataclass(frozen=True)
class OutputFormat:
    key: str
    label: str
    system_prompt_template: str
    user_prompt_template: str


def _tone_line(tone: Tone) -> str:
    return f"Write in a {tone.value} tone: {TONE_DESCRIPTIONS[tone]}."


TWITTER_THREAD = OutputFormat(
    key="twitter_thread",
    label="Twitter/X Thread",
    system_prompt_template=(
        "You are a social media copywriter who specializes in Twitter/X "
        "threads. Turn the given source content into a thread of 5-7 tweets. "
        "Rules: each tweet must be under 280 characters, the first tweet "
        "must hook the reader without giving everything away, number each "
        "tweet like '1/', '2/' etc, and the final tweet should include a "
        "clear call to action. {tone_line} "
        "Output ONLY the numbered tweets, one per line, nothing else."
    ),
    user_prompt_template="Source content:\n\n{content}",
)

LINKEDIN_POST = OutputFormat(
    key="linkedin_post",
    label="LinkedIn Post",
    system_prompt_template=(
        "You are a LinkedIn content strategist. Turn the given source "
        "content into a single LinkedIn post. Rules: start with a strong "
        "1-2 line hook, use short paragraphs and line breaks for "
        "readability, include 3-5 relevant hashtags at the end, keep the "
        "total length under 200 words. {tone_line} "
        "Output ONLY the post text."
    ),
    user_prompt_template="Source content:\n\n{content}",
)

EMAIL_SUMMARY = OutputFormat(
    key="email_summary",
    label="Email Newsletter Summary",
    system_prompt_template=(
        "You are an email newsletter editor. Summarize the given source "
        "content into a newsletter-ready section. Rules: include a short "
        "subject-line suggestion on the first line prefixed with "
        "'Subject: ', then a 3-4 sentence summary, then up to 3 bullet "
        "points of key takeaways. {tone_line}"
    ),
    user_prompt_template="Source content:\n\n{content}",
)

SEO_TAGS = OutputFormat(
    key="seo_tags",
    label="SEO Tags",
    system_prompt_template=(
        "You are an SEO specialist. Read the given source content and "
        "output exactly 5 SEO tags/keywords that best represent it, "
        "ordered from most to least relevant. Output ONLY a comma-"
        "separated list, nothing else."
    ),
    user_prompt_template="Source content:\n\n{content}",
)

TIKTOK_SCRIPT = OutputFormat(
    key="tiktok_script",
    label="TikTok/Shorts Script",
    system_prompt_template=(
        "You are a short-form video scriptwriter. Turn the given source content "
        "into a highly engaging vertical video script (under 60 seconds). "
        "Rules: start with a strong 3-second hook, alternate between visual cues "
        "placed in brackets like [Visual: show laptop screen] and voiceover text, "
        "keep the pacing fast, and include a call to action at the end. {tone_line}"
    ),
    user_prompt_template="Source content:\n\n{content}",
)

REDDIT_POST = OutputFormat(
    key="reddit_post",
    label="Reddit Post",
    system_prompt_template=(
        "You are an experienced Reddit contributor. Turn the given source content "
        "into an engaging text post optimized for Reddit. Rules: start with a catchy "
        "title suggestion prefixed with 'Title: ', use markdown formatting (bolding, "
        "bullet points, etc.) to make it highly readable, write in a conversational, "
        "value-first manner, and avoid corporate/marketing speak. {tone_line}"
    ),
    user_prompt_template="Source content:\n\n{content}",
)

ALL_FORMATS: list[OutputFormat] = [
    TWITTER_THREAD,
    LINKEDIN_POST,
    EMAIL_SUMMARY,
    SEO_TAGS,
    TIKTOK_SCRIPT,
    REDDIT_POST,
]
FORMATS_BY_KEY = {f.key: f for f in ALL_FORMATS}


def create_custom_format(label: str, custom_instructions: str) -> OutputFormat:
    """Create a dynamic OutputFormat object based on user input."""
    key = "custom_" + "".join(c if c.isalnum() else "_" for c in label.lower()).strip("_")
    return OutputFormat(
        key=key,
        label=label,
        system_prompt_template=(
            f"You are an expert copywriter. Task: {custom_instructions} "
            "Rules: {tone_line}"
        ),
        user_prompt_template="Source content:\n\n{content}",
    )


def build_messages(fmt: OutputFormat, content: str, tone: Tone) -> list[dict]:
    """Build the messages list for a chat-completion call for one format."""
    system = fmt.system_prompt_template.format(tone_line=_tone_line(tone))
    user = fmt.user_prompt_template.format(content=content)
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]

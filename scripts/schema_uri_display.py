"""Display GapMech's unregistered schema URIs as identifiers in the HTML reference."""
import re


def on_page_content(html, page, **kwargs):
    if not page.file.src_uri.startswith("elements/"):
        return html
    html = html.replace('href="https://w3id.org/linkml/DateOrDatetime"',
                        'href="https://linkml.io/linkml-model/latest/docs/DateOrDatetime/"')
    return re.sub(
        r'<a href="(https://w3id\.org/CultureBotAI/gapmech(?:/[^"<>]*)?)">[^<>]+</a>',
        r"<code>\1</code>", html,
    )

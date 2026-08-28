from urllib.parse import quote_plus


class SearchUrlBuilder:
    """Builds discoverable search URLs from source templates."""

    @staticmethod
    def build(source_config: dict, keywords: str, location: str) -> str | None:
        template = source_config.get('search_url_template')

        if not template:
            return None

        return template.format(
            keywords=quote_plus(keywords),
            location=quote_plus(location),
        )

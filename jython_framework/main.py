import sys
import os
import logging

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import config
from client import WPClient
from wp_models import parse_posts

def main():
    # type: () -> None
    """
    Main entry point for the JPressCore Jython Framework.
    Initializes the WordPress client and fetches recent posts.
    """
    logger.info("========================================")
    logger.info("      JPressCore - Jython Framework     ")
    logger.info("========================================")

    # Initialize Client
    logger.info("\n[+] Initializing WordPress Client...")
    client = WPClient(config.WP_URL, config.WP_USER, config.WP_APP_PASSWORD)

    # Fetch Posts
    logger.info("[+] Fetching latest posts from {}...".format(config.WP_URL))

    try:
        posts_data = client.get_posts()
        if posts_data:
            posts = parse_posts(posts_data)
            logger.info("[+] Found {} posts:".format(len(posts)))
            for p in posts:
                logger.info("    - [{}] {}".format(p.id, p.title))
        else:
            logger.warning("[-] No posts found or connection failed.")
            logger.warning("    (Note: If connection failed, check src/config.py and ensure WP is running)")

    except Exception as e:
        logger.error("[-] An error occurred: {}".format(e))
        logger.error("    (This is expected if there is no real WP site at localhost:8000)")

if __name__ == "__main__":
    main()

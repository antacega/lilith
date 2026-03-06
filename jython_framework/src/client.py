import base64
import json
import logging
from java.net import URL, HttpURLConnection
import java.lang.Exception
from java.io import BufferedReader, InputStreamReader, OutputStreamWriter
from java.nio.charset import StandardCharsets
from java.lang import StringBuilder
import config

logger = logging.getLogger(__name__)

class WPClient:
    """Client for interacting with the WordPress REST API using Jython."""

    def __init__(self, base_url, username, password):
        # type: (str, str, str) -> None
        """
        Initializes the WordPress client with API credentials.
        """
        self.base_url = base_url.rstrip("/")
        self.username = username
        self.password = password
        self.auth_header = self._get_auth_header()

    def _get_auth_header(self):
        # type: () -> str
        """
        Generates the Basic Authentication header.
        """
        creds = "{}:{}".format(self.username, self.password)
        encoded = base64.b64encode(creds.encode('utf-8'))
        return "Basic {}".format(encoded)

    def _read_stream(self, stream):
        # type: (java.io.InputStream) -> str
        """
        Helper method to read from a Java InputStream.
        """
        try:
            reader = BufferedReader(InputStreamReader(stream, StandardCharsets.UTF_8))
            response = StringBuilder()
            line = reader.readLine()
            while line is not None:
                response.append(line)
                line = reader.readLine()
            reader.close()
            return response.toString()
        except Exception as e:
            logger.error("Error reading stream: {}".format(e))
            return ""

    def _make_request(self, endpoint, method="GET", data=None):
        # type: (str, str, dict) -> dict
        """
        Makes an HTTP request to the WordPress API.
        """
        url_str = "{}/wp-json/wp/v2/{}".format(self.base_url, endpoint)

        try:
            url = URL(url_str)
            conn = url.openConnection()  # type: HttpURLConnection
            conn.setRequestMethod(method)
            conn.setRequestProperty("Authorization", self.auth_header)
            conn.setRequestProperty("Content-Type", "application/json")
            conn.setRequestProperty("User-Agent", "JPressCore-Jython-Agent")
            conn.setConnectTimeout(config.TIMEOUT)
            conn.setReadTimeout(config.TIMEOUT)

            if data and method in ["POST", "PUT"]:
                conn.setDoOutput(True)
                writer = OutputStreamWriter(conn.getOutputStream(), StandardCharsets.UTF_8)
                writer.write(json.dumps(data))
                writer.flush()
                writer.close()

            status = conn.getResponseCode()

            if 200 <= status < 300:
                response_str = self._read_stream(conn.getInputStream())
                return json.loads(response_str) if response_str else None
            else:
                logger.error("HTTP Error {}: {}".format(status, url_str))
                error_details = self._read_stream(conn.getErrorStream())
                if error_details:
                    logger.error("Details: {}".format(error_details))
                return None

        except Exception as e:
            # Catch Java-specific exceptions as well
            logger.error("Network request failed: {}".format(e))
            return None
        except java.lang.Exception as e:
            logger.error("Java Network request failed: {}".format(e.getMessage()))
            return None

    def get_posts(self):
        # type: () -> list
        """
        Retrieves a list of WordPress posts.
        """
        return self._make_request("posts")

    def create_post(self, title, content, status="draft"):
        # type: (str, str, str) -> dict
        """
        Creates a new WordPress post.
        """
        data = {
            "title": title,
            "content": content,
            "status": status
        }
        return self._make_request("posts", method="POST", data=data)

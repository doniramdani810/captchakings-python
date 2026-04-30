"""
CaptchaKings - AI-Powered CAPTCHA Solver SDK
https://captchakings.com

Solve reCAPTCHA, hCaptcha, Turnstile, FunCaptcha, GeeTest,
Amazon WAF, and 40+ more captcha types with AI.
"""

import requests
import base64
import time
import os


__version__ = "1.0.0"
__author__ = "CaptchaKings"


class CaptchaError(Exception):
    """Base exception for CaptchaKings errors."""
    def __init__(self, message, code=None):
        self.message = message
        self.code = code
        super().__init__(self.message)


class CaptchaResult:
    """Result object returned from captcha solving."""
    def __init__(self, data):
        self.text = data.get("prediction", data.get("text", ""))
        self.confidence = data.get("confidence", 0)
        self.token = data.get("token", self.text)
        self.process_time = data.get("process_time", 0)
        self.raw = data

    def __str__(self):
        return self.text

    def __repr__(self):
        return f"CaptchaResult(text='{self.text}', confidence={self.confidence})"


class CaptchaKings:
    """
    CaptchaKings API Client.

    Usage:
        solver = CaptchaKings(api_key="YOUR_API_KEY")
        result = solver.solve_image("captcha.png")
        print(result.text)
    """

    BASE_URL = "https://captchakings.com/api"

    def __init__(self, api_key=None, timeout=120, polling_interval=3,
                 max_retries=3, debug=False):
        """
        Initialize CaptchaKings solver.

        Args:
            api_key: Your CaptchaKings API key. Get one at https://captchakings.com/register
            timeout: Maximum time to wait for solution (seconds)
            polling_interval: Time between status checks (seconds)
            max_retries: Number of retries on failure
            debug: Enable debug logging
        """
        self.api_key = api_key or os.environ.get("CAPTCHAKINGS_API_KEY", "")
        if not self.api_key:
            raise CaptchaError(
                "API key is required. Get one at https://captchakings.com/register",
                code="NO_API_KEY"
            )
        self.timeout = timeout
        self.polling_interval = polling_interval
        self.max_retries = max_retries
        self.debug = debug
        self.session = requests.Session()
        self.session.headers.update({
            "X-API-Key": self.api_key,
            "Content-Type": "application/json",
            "User-Agent": f"CaptchaKings-Python/{__version__}"
        })

    def _log(self, msg):
        if self.debug:
            print(f"[CaptchaKings] {msg}")

    def _request(self, endpoint, data, files=None):
        """Send request to API."""
        url = f"{self.BASE_URL}/{endpoint}"
        self._log(f"POST {url}")

        for attempt in range(self.max_retries):
            try:
                if files:
                    # Multipart form data for file upload
                    headers = {"X-API-Key": self.api_key}
                    resp = self.session.post(
                        url, data=data, files=files,
                        headers=headers, timeout=self.timeout
                    )
                else:
                    resp = self.session.post(
                        url, json=data, timeout=self.timeout
                    )

                result = resp.json()
                self._log(f"Response: {result}")

                if result.get("success") or result.get("prediction"):
                    return CaptchaResult(result)
                elif result.get("error"):
                    raise CaptchaError(result["error"], code=result.get("code"))
                else:
                    return CaptchaResult(result)

            except requests.exceptions.RequestException as e:
                self._log(f"Attempt {attempt+1} failed: {e}")
                if attempt == self.max_retries - 1:
                    raise CaptchaError(f"Network error: {e}", code="NETWORK_ERROR")
                time.sleep(2 ** attempt)  # Exponential backoff

    # =============================================
    # Text / Image Captcha
    # =============================================

    def solve_image(self, image_path):
        """
        Solve a text/image captcha from a file path.

        Args:
            image_path: Path to the captcha image file

        Returns:
            CaptchaResult with .text, .confidence, .process_time
        """
        if not os.path.exists(image_path):
            raise CaptchaError(f"File not found: {image_path}")

        with open(image_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode("utf-8")

        return self._request("process.php", {
            "image": image_data,
            "type": "text"
        })

    def solve_image_base64(self, base64_string):
        """
        Solve a captcha from a base64-encoded image string.

        Args:
            base64_string: Base64-encoded image data

        Returns:
            CaptchaResult
        """
        return self._request("process.php", {
            "image": base64_string,
            "type": "text"
        })

    def solve_image_url(self, image_url):
        """
        Solve a captcha from an image URL.

        Args:
            image_url: URL of the captcha image

        Returns:
            CaptchaResult
        """
        return self._request("process.php", {
            "image_url": image_url,
            "type": "text"
        })

    # =============================================
    # reCAPTCHA
    # =============================================

    def recaptcha_v2(self, sitekey, url, invisible=False):
        """
        Solve reCAPTCHA v2.

        Args:
            sitekey: The data-sitekey attribute value
            url: The page URL where captcha is loaded
            invisible: True for invisible reCAPTCHA

        Returns:
            str: g-recaptcha-response token
        """
        result = self._request("process.php", {
            "type": "recaptcha_v2",
            "sitekey": sitekey,
            "url": url,
            "invisible": invisible
        })
        return result.token

    def recaptcha_v3(self, sitekey, url, action="verify", min_score=0.7):
        """
        Solve reCAPTCHA v3.

        Args:
            sitekey: The site key
            url: The page URL
            action: The action parameter
            min_score: Minimum score (0.1 - 0.9)

        Returns:
            str: g-recaptcha-response token
        """
        result = self._request("process.php", {
            "type": "recaptcha_v3",
            "sitekey": sitekey,
            "url": url,
            "action": action,
            "min_score": min_score
        })
        return result.token

    # =============================================
    # hCaptcha
    # =============================================

    def hcaptcha(self, sitekey, url):
        """
        Solve hCaptcha.

        Args:
            sitekey: The data-sitekey attribute
            url: The page URL

        Returns:
            str: hCaptcha response token
        """
        result = self._request("process.php", {
            "type": "hcaptcha",
            "sitekey": sitekey,
            "url": url
        })
        return result.token

    # =============================================
    # Cloudflare Turnstile
    # =============================================

    def turnstile(self, sitekey, url):
        """
        Solve Cloudflare Turnstile.

        Args:
            sitekey: The Turnstile site key
            url: The page URL

        Returns:
            str: Turnstile token
        """
        result = self._request("process.php", {
            "type": "turnstile",
            "sitekey": sitekey,
            "url": url
        })
        return result.token

    # =============================================
    # FunCaptcha (Arkose Labs)
    # =============================================

    def funcaptcha(self, public_key, url, service_url=None):
        """
        Solve FunCaptcha / Arkose Labs.

        Args:
            public_key: The FunCaptcha public key
            url: The page URL
            service_url: Optional Arkose service URL

        Returns:
            str: FunCaptcha token
        """
        data = {
            "type": "funcaptcha",
            "public_key": public_key,
            "url": url
        }
        if service_url:
            data["service_url"] = service_url
        result = self._request("process.php", data)
        return result.token

    # =============================================
    # GeeTest
    # =============================================

    def geetest(self, captcha_id, url, gt=None, challenge=None):
        """
        Solve GeeTest v3/v4.

        Args:
            captcha_id: GeeTest captcha ID
            url: The page URL
            gt: GT parameter (v3)
            challenge: Challenge parameter (v3)

        Returns:
            CaptchaResult with solution data
        """
        data = {
            "type": "geetest",
            "captcha_id": captcha_id,
            "url": url
        }
        if gt:
            data["gt"] = gt
        if challenge:
            data["challenge"] = challenge
        return self._request("process.php", data)

    # =============================================
    # Amazon WAF
    # =============================================

    def amazon_waf(self, sitekey, url, iv=None, context=None):
        """
        Solve Amazon WAF Captcha.

        Args:
            sitekey: AWS WAF site key
            url: The page URL
            iv: IV parameter
            context: Context parameter

        Returns:
            str: AWS WAF token
        """
        data = {
            "type": "amazon_waf",
            "sitekey": sitekey,
            "url": url
        }
        if iv:
            data["iv"] = iv
        if context:
            data["context"] = context
        result = self._request("process.php", data)
        return result.token

    # =============================================
    # DataDome
    # =============================================

    def datadome(self, captcha_url, url, proxy=None):
        """
        Solve DataDome captcha.

        Args:
            captcha_url: DataDome captcha URL
            url: The page URL
            proxy: Optional proxy string

        Returns:
            str: DataDome cookie
        """
        data = {
            "type": "datadome",
            "captcha_url": captcha_url,
            "url": url
        }
        if proxy:
            data["proxy"] = proxy
        result = self._request("process.php", data)
        return result.token

    # =============================================
    # MTCaptcha
    # =============================================

    def mtcaptcha(self, sitekey, url):
        """Solve MTCaptcha."""
        result = self._request("process.php", {
            "type": "mtcaptcha",
            "sitekey": sitekey,
            "url": url
        })
        return result.token

    # =============================================
    # Slider / Rotate
    # =============================================

    def slider(self, image, background=None):
        """
        Solve slider captcha. Returns slide distance.

        Args:
            image: Base64 slider image
            background: Base64 background image

        Returns:
            CaptchaResult with distance
        """
        data = {"type": "slider", "image": image}
        if background:
            data["background"] = background
        return self._request("process.php", data)

    def rotate(self, image):
        """
        Solve rotate captcha. Returns rotation angle.

        Args:
            image: Base64 image to rotate

        Returns:
            CaptchaResult with angle
        """
        return self._request("process.php", {
            "type": "rotate",
            "image": image
        })

    # =============================================
    # Account
    # =============================================

    def get_balance(self):
        """
        Check remaining credits.

        Returns:
            int: Number of credits remaining
        """
        result = self._request("validate_key.php", {})
        return result.raw.get("credits", 0)

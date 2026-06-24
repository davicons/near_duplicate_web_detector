import ipaddress
import socket
from urllib.parse import urlparse

from django.conf import settings


class UrlRejectedError(ValueError):
    pass


def validate_public_http_url(url):
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise UrlRejectedError("Only HTTP and HTTPS URLs are accepted.")
    if not parsed.hostname:
        raise UrlRejectedError("URL must include a hostname.")

    host = parsed.hostname.strip().lower()
    if host == "localhost" or host.endswith(".localhost"):
        if _allow_local_capture():
            return url
        raise UrlRejectedError("Localhost URLs are not allowed.")

    try:
        ip = ipaddress.ip_address(host)
        if ip.is_loopback and _allow_local_capture():
            return url
        _reject_private_ip(ip)
    except ValueError:
        _reject_resolved_private_ips(host)

    return url


def _allow_local_capture():
    return bool(getattr(settings, "DEBUG", False) and getattr(settings, "ALLOW_LOCAL_CAPTURE", False))


def _reject_resolved_private_ips(host):
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror as exc:
        raise UrlRejectedError("URL hostname could not be resolved.") from exc

    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        _reject_private_ip(ip)


def _reject_private_ip(ip):
    if (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    ):
        raise UrlRejectedError("Private, local, or otherwise non-public IP addresses are not allowed.")

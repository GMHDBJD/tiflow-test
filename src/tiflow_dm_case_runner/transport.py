from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Protocol

from .model import RenderedRequest, Response


class Transport(Protocol):
    def send(self, request: RenderedRequest, context: dict[str, object]) -> Response:
        ...


class MockTransport:
    def send(self, request: RenderedRequest, context: dict[str, object]) -> Response:
        if request.operation_id == "TidbService_CreateTidb":
            return Response(
                status_code=200,
                body={
                    "tidbId": "mock-tidb-0001",
                    "displayName": request.body.get("displayName", "ng-console-cluster-dm"),
                    "regionId": request.body.get("regionId"),
                    "cloudProvider": request.body.get("cloudProvider"),
                    "state": "CREATING",
                    "source": "mock",
                },
            )
        return Response(status_code=404, body={"error": f"no mock for {request.operation_id}"})


class LiveTransport:
    def __init__(self, host: str, token: str) -> None:
        self.host = host
        self.token = token

    @classmethod
    def from_env(cls, context: dict[str, object]) -> "LiveTransport":
        token = os.environ.get("TIDB_CLOUD_TOKEN")
        if not token:
            raise RuntimeError("TIDB_CLOUD_TOKEN is required for live mode")
        host = os.environ.get("TIDB_CLOUD_HOST") or str(context.get("host", ""))
        if not host:
            raise RuntimeError("TIDB_CLOUD_HOST or scenario context.host is required for live mode")
        return cls(host=host, token=token)

    def send(self, request: RenderedRequest, context: dict[str, object]) -> Response:
        url = f"https://{self.host}{request.path}"
        payload = json.dumps(request.body).encode("utf-8") if request.body else None
        headers = {
            "accept": "application/json",
            "authorization": f"Bearer {self.token}",
            "content-type": "application/json",
            **request.headers,
        }
        urllib_request = urllib.request.Request(
            url=url,
            data=payload,
            headers=headers,
            method=request.method,
        )
        try:
            with urllib.request.urlopen(urllib_request, timeout=30) as response:
                body = response.read().decode("utf-8")
                return Response(
                    status_code=response.status,
                    body=json.loads(body) if body else {},
                )
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8")
            parsed = json.loads(body) if body else {}
            return Response(status_code=exc.code, body=parsed)

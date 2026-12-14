const apiUrl = () => process.env.CONNECTORLENS_API_URL ?? "http://127.0.0.1:8000";
type Context = { params: Promise<{ action: string }> };

async function forward(request: Request, context: Context, action: string) {
  if ((await context.params).action !== action) {
    return Response.json({ detail: "ไม่พบปลายทาง API" }, { status: 404 });
  }

  const contentType = request.headers.get("content-type");
  const options = {
    method: request.method,
    body: request.body,
    headers: contentType ? { "content-type": contentType } : undefined,
    duplex: "half",
    cache: "no-store",
    signal: AbortSignal.any([request.signal, AbortSignal.timeout(90_000)]),
  } as const;

  try {
    const response = await fetch(new URL(`/${action}`, apiUrl()), options);
    return new Response(response.body, {
      status: response.status,
      headers: { "content-type": response.headers.get("content-type") ?? "application/json" },
    });
  } catch {
    return Response.json({ detail: "ติดต่อระบบวิเคราะห์ไม่ได้ กรุณาลองใหม่" }, { status: 502 });
  }
}

export function GET(request: Request, context: Context) {
  return forward(request, context, "models");
}

export function POST(request: Request, context: Context) {
  return forward(request, context, "analyze");
}

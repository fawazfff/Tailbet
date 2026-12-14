/** Thrown for every non-2xx response. Kept errors are always JSON `{"error": "..."}`. */
export class KeptError extends Error {
  readonly status: number;
  readonly body: unknown;

  constructor(status: number, message: string, body?: unknown) {
    super(message);
    this.name = "KeptError";
    this.status = status;
    this.body = body;
  }
}

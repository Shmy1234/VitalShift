import OpenAI from "openai";
import { cell, interval, names, Selection, Study } from "../runs/study";
export function evidence(data: Study, s: Selection) {
  const i = cell(data, s)[s.metric];
  return (
    "Synthetic study · " +
    data.config.n_patients +
    " training patients per site. " +
    names[s.train] +
    " to " +
    names[s.test] +
    ", " +
    s.method +
    " training. " +
    s.metric.toUpperCase() +
    " mean and 95% bootstrap interval across " +
    data.seeds.length +
    " seeds: " +
    interval(i) +
    "."
  );
}
export async function answer(data: Study, s: Selection, question: string) {
  const source = evidence(data, s);
  if (!process.env.OPENAI_API_KEY)
    return new Response(
      source +
        " " +
        (s.metric === "ece"
          ? "Lower values mean less calibration error."
          : "Higher values mean better discrimination.") +
        " The bounds reflect variation across seeds, not the range of individual predictions. Live answers are unavailable. Select another cell to see its saved explanation.",
    );
  const stream = await new OpenAI().responses.create({
    model: process.env.OPENAI_MODEL || "gpt-5-nano",
    instructions:
      "Explain only this synthetic matrix cell and its uncertainty. Decline unrelated requests. Never give clinical advice. Use plain text, no more than four sentences. Include the supplied interval. Evidence: " +
      source,
    input: question,
    max_output_tokens: 700,
    stream: true,
  });
  return new Response(
    new ReadableStream({
      async start(controller) {
        const emit = (s: string) => controller.enqueue(new TextEncoder().encode(s));
        emit(source + " ");
        try {
          for await (const event of stream)
            if (event.type === "response.output_text.delta") emit(event.delta);
        } catch {
          emit("Connection interrupted. Open the cited interval or retry.");
        }
        controller.close();
      },
    }),
  );
}

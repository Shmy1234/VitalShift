import { Hills } from "@/components/scenery/Hills";
import { Demo } from "@/components/brand/Controls";
import { Cases } from "@/components/ui/Cases";
export default function Home() {
  return (
    <>
      <section className="hero">
        <Hills />
        <div>
          <p>Same physiology. Different observations.</p>
          <h1>
            What does a risk
            <br />
            model really learn?
          </h1>
          <p>
            Change how often a hospital takes measurements. See what happens to predictions for
            synthetic patients.
          </p>
          <Demo />
        </div>
      </section>
      <Cases />
    </>
  );
}

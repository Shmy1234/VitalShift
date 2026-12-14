import { Hills } from "@/components/scenery/Hills";
import { Demo } from "@/components/brand/Controls";
import { Cases } from "@/components/ui/Cases";
import { Count, Reveal } from "@/components/brand/Motion";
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
      <Reveal as="section" className="metrics" label="Headline results">
        <dl>
          <div>
            <dt>AUROC drop, Site B training</dt>
            <dd>
              <Count value="+0.096 (0.057 to 0.141)" />
            </dd>
          </div>
          <div>
            <dt>Drop removed by randomized sampling</dt>
            <dd>
              <Count value="+0.037 (0.003 to 0.072)" />
            </dd>
          </div>
          <div>
            <dt>ECE rise removed, Site C training</dt>
            <dd>
              <Count value="+0.057 (0.025 to 0.091)" />
            </dd>
          </div>
          <div>
            <dt>Seeds per study, all simulated</dt>
            <dd>
              <Count value="10" />
            </dd>
          </div>
        </dl>
      </Reveal>
      <Reveal>
        <Cases />
      </Reveal>
    </>
  );
}

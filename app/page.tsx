import Link from "next/link";
import { Companies } from "./home/brands";
import { Cover } from "./home/cover";
import { IntroVideo } from "./home/intro-player";
import { Academics, Contact, LinkedIn, Numbers, Recommendations, Snapshot } from "./home/sections";

// The home page, in Nikhil's order (01SCALE-V1-E0-36 to 01SCALE-V1-E0-42): cover, hero, snapshot, numbers,
// companies worked for (with what I owned), academics, recommendations, LinkedIn, contact.
export default function Home() {
  return (
    <>
      <Cover />

      <section className="hero">
        <div className="container hero-grid">
          <div>
            <p className="eyebrow">Product portfolio</p>
            <h1>Working prototypes, built hands-on</h1>
            <p className="lead">
              01scale is a live portfolio of products I have built in my career,
              rebuilt one module at a time and shipped here as working demos.
            </p>
            <Link href="/products" className="button">
              See the products
            </Link>
          </div>
          {/* The 60-second tour (01SCALE-V1-E0-58): beside the text on wide screens, under it on a phone. */}
          <IntroVideo />
        </div>
      </section>

      <Snapshot />
      <Numbers />
      <Companies />
      <Academics />
      <Recommendations />
      <LinkedIn />
      <Contact />
    </>
  );
}

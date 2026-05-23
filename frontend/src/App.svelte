<script>
  import { onMount } from "svelte";

  let profile = null;
  let error = "";
  let currentView = "home";

  const setView = (view) => {
    currentView = view;
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  onMount(async () => {
    try {
      const response = await fetch("/api/profile");
      if (!response.ok) {
        throw new Error("Failed to load profile content.");
      }

      profile = await response.json();
    } catch (err) {
      error = err instanceof Error ? err.message : "Unknown error";
    }
  });
</script>

<svelte:head>
  <title>Thomas Ogolla | Performance Growth Systems</title>
</svelte:head>

{#if error}
  <main class="status-shell">
    <section class="status-card">
      <p class="eyebrow">Content error</p>
      <h1>The profile content could not be loaded.</h1>
      <p>{error}</p>
    </section>
  </main>
{:else if !profile}
  <main class="status-shell">
    <section class="status-card">
      <p class="eyebrow">Loading</p>
      <h1>Loading growth systems site...</h1>
    </section>
  </main>
{:else}
  <div class="site-shell">
    <header class="topbar">
      <button class="brand" type="button" on:click={() => setView("home")}>
        {profile.brand.name}
      </button>

      <nav class="nav" aria-label="Primary">
        {#each profile.nav as item}
          <button
            type="button"
            class:active={currentView === item.id}
            on:click={() => setView(item.id)}
          >
            {item.label}
          </button>
        {/each}
      </nav>
    </header>

    {#if currentView === "home"}
      <main>
        <section class="hero-section">
          <div class="hero-copy">
            <p class="eyebrow badge">{profile.home.eyebrow}</p>
            <h1>
              I help businesses turn ads, data, CRM, and operations into
              <span>measurable growth systems.</span>
            </h1>
            <p class="lead">{profile.home.lead}</p>

            <div class="actions">
              {#each profile.home.actions as action}
                <button class={`button ${action.style}`} type="button" on:click={() => setView(action.view)}>
                  {action.label}
                  {#if action.style === "primary"}
                    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M12 5l7 7-7 7" /></svg>
                  {/if}
                </button>
              {/each}
            </div>
          </div>

          <div class="hero-images" aria-label="Work imagery">
            <img class="image-tall" src={profile.images.meeting} alt="People discussing business systems" />
            <img src={profile.images.dashboard} alt="Analytics dashboard" />
            <img src={profile.images.planning} alt="Planning and operations work" />
          </div>
        </section>

        <section class="band problem-section">
          <div class="section-heading narrow">
            <h2>{profile.home.problem.title}</h2>
          </div>

          <div class="problem-grid">
            {#each profile.home.problem.items as item}
              <article class="problem-card">
                <span aria-hidden="true">x</span>
                <p>{item}</p>
              </article>
            {/each}
          </div>
        </section>

        <section class="section-block">
          <div class="section-heading split">
            <div>
              <h2>{profile.home.servicesTitle}</h2>
              <p>{profile.home.servicesLead}</p>
            </div>
            <button class="button primary compact" type="button" on:click={() => setView("services")}>
              All Services
            </button>
          </div>

          <div class="service-grid">
            {#each profile.services.items as service}
              <article class="service-card">
                <div class="icon-box" aria-hidden="true"></div>
                <h3>{service.title}</h3>
                <p>{service.description}</p>
              </article>
            {/each}
          </div>
        </section>

        <section class="gallery-section">
          <p class="eyebrow">{profile.home.workLabel}</p>
          <div class="gallery-grid">
            <img src={profile.images.team} alt="Team working through a project" />
            <img src={profile.images.workshop} alt="Strategy workshop" />
            <img src={profile.images.analytics} alt="Analytics reporting workspace" />
            <img src={profile.images.planning} alt="Operational planning session" />
          </div>
        </section>
      </main>
    {:else if currentView === "services"}
      <main class="page-section">
        <section class="page-intro">
          <h1>{profile.services.title}</h1>
          <p>{profile.services.lead}</p>
        </section>

        <div class="expanded-service-grid">
          {#each profile.services.items as service}
            <article class="expanded-card">
              <div class="icon-box" aria-hidden="true"></div>
              <div>
                <h3>{service.title}</h3>
                <p>{service.description}</p>
                <div class="tag-list">
                  {#each service.tags as tag}
                    <span>{tag}</span>
                  {/each}
                </div>
              </div>
            </article>
          {/each}
        </div>

        <section class="section-block flush">
          <h2 class="small-title">Case Study Previews</h2>
          <div class="case-grid">
            {#each profile.services.caseStudies as study}
              <article class="case-card">
                <h3>{study.title}</h3>
                <p class="label">Problem</p>
                <p>{study.problem}</p>
                <p class="label">Solution</p>
                <p>{study.solution}</p>
                <p class="label">Result</p>
                <strong>{study.result}</strong>
              </article>
            {/each}
          </div>
          <button class="button primary lower" type="button" on:click={() => setView("contact")}>
            Request a Growth Systems Audit
          </button>
        </section>
      </main>
    {:else if currentView === "framework"}
      <main class="page-section">
        <section class="page-intro">
          <h1>{profile.framework.title}</h1>
          <p>{profile.framework.lead}</p>
        </section>

        <div class="framework-grid">
          {#each profile.framework.steps as step}
            <article class="framework-card">
              <span class="step-number">{step.number}</span>
              <h3>{step.title}</h3>
              <p>{step.description}</p>
              <ul>
                {#each step.points as point}
                  <li>{point}</li>
                {/each}
              </ul>
            </article>
          {/each}
        </div>

        <section class="process-panel">
          <h2 class="small-title">How It Works</h2>
          <div class="process-track">
            {#each profile.framework.steps as step, index}
              <article>
                <span>{step.number}</span>
                <h3>{step.title}</h3>
                <p>{step.description}</p>
              </article>
              {#if index < profile.framework.steps.length - 1}
                <div class="connector" aria-hidden="true"></div>
              {/if}
            {/each}
          </div>
        </section>

        <div class="gallery-grid lower-gallery">
          <img src={profile.images.dashboard} alt="Framework in action dashboard" />
          <img src={profile.images.team} alt="Framework workshop" />
          <img src={profile.images.analytics} alt="Reporting workflow" />
          <img src={profile.images.workshop} alt="Team planning growth systems" />
        </div>
        <button class="button primary lower" type="button" on:click={() => setView("contact")}>
          Start Your Growth Systems Journey
        </button>
      </main>
    {:else if currentView === "projects"}
      <main class="page-section">
        <section class="page-intro">
          <h1>{profile.projects.title}</h1>
          <p>{profile.projects.lead}</p>
        </section>

        <div class="project-list">
          {#each profile.projects.items as project}
            <article class="project-card">
              <div class="project-main">
                <span class="category">{project.category}</span>
                <h3>{project.title}</h3>
                <p>{project.description}</p>
                <p class="label">Technologies</p>
                <div class="tech-list">
                  {#each project.technologies as technology}
                    <span>{technology}</span>
                  {/each}
                </div>
              </div>

              <aside class="metrics-panel">
                <p class="label">Key Metrics</p>
                {#each project.metrics as metric}
                  <div class="metric-row">
                    <strong>{metric.value}</strong>
                    <span>{metric.label}</span>
                  </div>
                {/each}
              </aside>

              {#if project.pipeline.length}
                <div class="pipeline">
                  <p class="label">Workflow Pipeline</p>
                  <div>
                    {#each project.pipeline as step}
                      <span>{step}</span>
                    {/each}
                  </div>
                </div>
              {/if}
            </article>
          {/each}
        </div>
        <button class="button primary lower" type="button" on:click={() => setView("contact")}>
          Discuss Your Project
        </button>
      </main>
    {:else if currentView === "experience"}
      <main class="page-section">
        <section class="page-intro">
          <h1>{profile.experience.title}</h1>
          <p>{profile.experience.lead}</p>
        </section>

        <div class="stats-grid">
          {#each profile.experience.stats as stat}
            <article>
              <strong>{stat.value}</strong>
              <h3>{stat.label}</h3>
              <p>{stat.detail}</p>
            </article>
          {/each}
        </div>

        <section class="section-block flush">
          <h2 class="small-title">Technical Expertise</h2>
          <div class="expertise-grid">
            {#each profile.experience.expertise as group}
              <article class="expertise-card">
                <h3>{group.title}</h3>
                <div class="tag-list">
                  {#each group.skills as skill}
                    <span>{skill}</span>
                  {/each}
                </div>
              </article>
            {/each}
          </div>
        </section>

        <section class="work-card">
          <h2 class="small-title">Notable Work</h2>
          {#each profile.experience.notableWork as item}
            <article>
              <h3>{item.title}</h3>
              <p>{item.detail}</p>
            </article>
          {/each}
        </section>
      </main>
    {:else if currentView === "about"}
      <main class="page-section">
        <section class="page-intro">
          <h1>{profile.about.title}</h1>
          <p>{profile.about.lead}</p>
        </section>

        <div class="about-gallery">
          <img class="tall" src={profile.images.workshop} alt="Consulting work" />
          <img src={profile.images.team} alt="Team meeting" />
          <img src={profile.images.dashboard} alt="Business data" />
        </div>

        <section class="work-card">
          <h2 class="small-title">Background</h2>
          {#each profile.about.background as paragraph}
            <p>{paragraph}</p>
          {/each}
          <div class="competency-wrap">
            <p class="label">Core Competencies</p>
            <div class="competency-grid">
              {#each profile.about.competencies as competency}
                <article>
                  <h3>{competency.title}</h3>
                  <p>{competency.description}</p>
                </article>
              {/each}
            </div>
          </div>
        </section>

        <section class="cta-panel">
          <h2>{profile.brand.summary}</h2>
          <button class="button primary" type="button" on:click={() => setView("contact")}>
            Let's Work Together
          </button>
        </section>
      </main>
    {:else if currentView === "contact"}
      <main class="page-section">
        <section class="page-intro">
          <h1>{profile.contact.title}</h1>
          <p>{profile.contact.lead}</p>
        </section>

        <div class="contact-layout">
          <form class="contact-form">
            <h2 class="small-title">{profile.contact.formTitle}</h2>
            <label>
              Name
              <input placeholder="Your full name" />
            </label>
            <label>
              Email
              <input type="email" placeholder="your.email@company.com" />
            </label>
            <label>
              Company
              <input placeholder="Your company name" />
            </label>
            <label>
              Service Interest
              <select>
                <option>Select a service</option>
                {#each profile.contact.services as service}
                  <option>{service}</option>
                {/each}
              </select>
            </label>
            <label>
              Message
              <textarea rows="5" placeholder="Tell me about your current systems and what you're looking to improve..."></textarea>
            </label>
            <button class="button primary full" type="button">Send Message</button>
          </form>

          <aside class="contact-side">
            <section class="side-card">
              <h2 class="small-title">Get in Touch</h2>
              {#each profile.contact.details as detail}
                <article class="contact-detail">
                  <span class="icon-box small" aria-hidden="true"></span>
                  <div>
                    <p>{detail.label}</p>
                    <strong>{detail.value}</strong>
                  </div>
                </article>
              {/each}
            </section>

            <section class="side-card muted">
              <h2 class="small-title">What to Expect</h2>
              <ul>
                {#each profile.contact.expectations as item}
                  <li>{item}</li>
                {/each}
              </ul>
            </section>

            <img class="contact-image" src={profile.images.team} alt="Collaboration session" />
          </aside>
        </div>
      </main>
    {/if}

    <footer class="footer">
      <div class="footer-brand">
        <h2>{profile.brand.name}</h2>
        <p>{profile.brand.summary}</p>
        <p>{profile.brand.location}</p>
      </div>

      <div>
        <h3>Quick Links</h3>
        <div class="footer-links">
          {#each profile.nav as item}
            <button type="button" on:click={() => setView(item.id)}>{item.label}</button>
          {/each}
        </div>
      </div>

      <div>
        <h3>Services</h3>
        <div class="footer-links">
          <span>Performance Ads</span>
          <span>CRM Systems</span>
          <span>Data Dashboards</span>
          <span>ERP Solutions</span>
          <span>Automation</span>
        </div>
      </div>

      <div class="footer-bottom">
        <p>&copy; 2026 Thomas Ogolla. All rights reserved.</p>
        <div>
          <button type="button">Privacy Policy</button>
          <button type="button">Terms of Service</button>
        </div>
      </div>
    </footer>
  </div>
{/if}

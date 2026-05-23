<script>
  import { onMount } from "svelte";

  let profile = null;
  let error = "";
  let currentView = "home";
  let currentProjectSlug = "";
  let currentPostSlug = "";
  let contactForm = {
    name: "",
    email: "",
    company: "",
    website: "",
    service: "",
    message: ""
  };
  let contactStatus = "";
  let contactStatusType = "";
  let isSubmittingContact = false;
  let newsletterEmail = "";
  let newsletterStatus = "";
  let newsletterStatusType = "";
  let isSubmittingNewsletter = false;

  $: projects = profile?.work?.items ?? [];
  $: posts = profile?.blog?.posts ?? [];
  $: featuredProjects = projects.filter((project) => project.featured).slice(0, 3);
  $: activeProject =
    projects.find((project) => project.slug === currentProjectSlug) ?? projects[0];
  $: activeProjectIndex = projects.findIndex(
    (project) => project.slug === activeProject?.slug
  );
  $: nextProject =
    projects.length > 1
      ? projects[(activeProjectIndex + 1) % projects.length]
      : null;
  $: activePost =
    posts.find((post) => post.slug === currentPostSlug) ?? posts[0];
  $: activePostIndex = posts.findIndex((post) => post.slug === activePost?.slug);
  $: nextPost =
    posts.length > 1 ? posts[(activePostIndex + 1) % posts.length] : null;

  const scrollTop = () => {
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const setView = (view) => {
    currentView = view;
    currentProjectSlug = "";
    currentPostSlug = "";
    scrollTop();
  };

  const openProject = (slug) => {
    currentProjectSlug = slug;
    currentPostSlug = "";
    currentView = "project";
    scrollTop();
  };

  const openPost = (slug) => {
    currentPostSlug = slug;
    currentProjectSlug = "";
    currentView = "post";
    scrollTop();
  };

  const submitContact = async () => {
    contactStatus = "";
    contactStatusType = "";
    isSubmittingContact = true;

    try {
      const response = await fetch("/api/contact", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify(contactForm)
      });
      const result = await response.json();

      if (!response.ok || !result.success) {
        throw new Error(result.message || "Your message could not be sent.");
      }

      contactStatus = result.message || "Thanks - your message has been sent successfully.";
      contactStatusType = "success";
      contactForm = {
        name: "",
        email: "",
        company: "",
        website: "",
        service: profile?.contact?.serviceOptions?.[0] ?? "",
        message: ""
      };
    } catch (err) {
      contactStatus = err instanceof Error ? err.message : "Your message could not be sent.";
      contactStatusType = "error";
    } finally {
      isSubmittingContact = false;
    }
  };

  const submitNewsletter = async () => {
    newsletterStatus = "";
    newsletterStatusType = "";
    isSubmittingNewsletter = true;

    try {
      const response = await fetch("/api/newsletter", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          email: newsletterEmail,
          source: "website_footer"
        })
      });
      const result = await response.json();

      if (!response.ok || !result.success) {
        throw new Error(result.message || "Your subscription could not be saved.");
      }

      newsletterStatus = result.message || "You're subscribed - thanks for joining the newsletter.";
      newsletterStatusType = "success";
      newsletterEmail = "";
    } catch (err) {
      newsletterStatus =
        err instanceof Error ? err.message : "Your subscription could not be saved.";
      newsletterStatusType = "error";
    } finally {
      isSubmittingNewsletter = false;
    }
  };

  onMount(async () => {
    try {
      const response = await fetch("/api/profile");
      if (!response.ok) {
        throw new Error("Failed to load site content.");
      }

      profile = await response.json();
      contactForm.service = profile.contact.serviceOptions[0] ?? "";
    } catch (err) {
      error = err instanceof Error ? err.message : "Unknown error";
    }
  });
</script>

<svelte:head>
  <title>Tom Ogolla | CX & Performance </title>
</svelte:head>

{#if error}
  <main class="status-shell">
    <section class="status-card">
      <p class="eyebrow">Content error</p>
      <h1>The site content could not be loaded.</h1>
      <p>{error}</p>
    </section>
  </main>
{:else if !profile}
  <main class="status-shell">
    <section class="status-card">
      <p class="eyebrow">Loading</p>
      <h1>Loading site...</h1>
    </section>
  </main>
{:else}
  <div class="site-shell">
    <header class="topbar">
      <button class="brand" type="button" on:click={() => setView("home")}>
        <span>{profile.brand.name}</span>
        <small>{profile.brand.positioning}</small>
      </button>

      <nav class="nav" aria-label="Primary">
        {#each profile.nav as item}
          <button
            type="button"
            class:active={currentView === item.id || (item.id === "blog" && currentView === "post") || (item.id === "work" && currentView === "project")}
            on:click={() => setView(item.id)}
          >
            {item.label}
          </button>
        {/each}
      </nav>
    </header>

    {#if currentView === "home"}
      <main>
        <section class="home-hero">
          <div class="hero-grid">
            <div class="hero-copy">
              <p class="eyebrow">{profile.brand.positioning}</p>
              <h1>{profile.home.headline}</h1>
              <p>{profile.home.subheadline}</p>
              <div class="actions">
                {#each profile.home.ctas as action}
                  <button
                    class={`button ${action.style}`}
                    type="button"
                    on:click={() => setView(action.view)}
                  >
                    {action.label}
                  </button>
                {/each}
              </div>
            </div>

            <aside class="hero-media">
              <img src={profile.images.hero} alt="Consulting workspace with systems planning" />
            </aside>
          </div>

          <div class="service-summary">
            <p>{profile.home.summary}</p>
          </div>
        </section>

        <section class="section selected-work">
          <div class="section-heading">
            <p class="eyebrow">Selected Work</p>
            <h2>Systems that connect growth activity to operational visibility.</h2>
          </div>

          <div class="featured-grid">
            {#each featuredProjects as project}
              <button class="featured-card" type="button" on:click={() => openProject(project.slug)}>
                <img src={project.image} alt={`${project.name} preview`} />
                <span>{project.tags[0]}</span>
                <h3>{project.name}</h3>
                <p>{project.description}</p>
              </button>
            {/each}
          </div>
        </section>

        <section class="section services-preview">
          <div class="section-heading split">
            <div>
              <p class="eyebrow">Services</p>
              <h2>Strategy, systems, and execution across the growth stack.</h2>
            </div>
            <button class="text-link" type="button" on:click={() => setView("services")}>
              Explore Services
            </button>
          </div>

          <div class="pillar-grid">
            {#each profile.services.categories.slice(0, 4) as service}
              <article class="pillar-card">
                <h3>{service.title}</h3>
                <p>{service.description}</p>
              </article>
            {/each}
          </div>
        </section>

        <section class="framework-band">
          <div>
            <p class="eyebrow">Performance Framework</p>
            <h2>Acquisition > Commerce > CRM > Operations > Reporting > Decisions</h2>
          </div>
          <div class="framework-steps">
            {#each profile.home.framework as item}
              <span>{item}</span>
            {/each}
          </div>
        </section>

        <section class="section about-preview">
          <div class="about-copy">
            <p class="eyebrow">About</p>
            <h2>A systems-first operator for growth infrastructure.</h2>
          </div>
          <p>{profile.home.aboutPreview}</p>
          <button class="text-link" type="button" on:click={() => setView("about")}>
            Read About
          </button>
        </section>

        <section class="cta-panel">
          <p class="eyebrow">Start</p>
          <h2>{profile.home.finalCta.headline}</h2>
          <p>{profile.home.finalCta.body}</p>
          <button class="button primary" type="button" on:click={() => setView("contact")}>
            Start a Project
          </button>
        </section>
      </main>
    {:else if currentView === "work"}
      <main class="page-shell">
        <section class="page-hero">
          <p class="eyebrow">Work</p>
          <h1>{profile.work.headline}</h1>
          <p>{profile.work.subheadline}</p>
        </section>

        <section class="work-list" aria-label="Project list">
          {#each projects as project}
            <div
              class="work-card"
              role="button"
              tabindex="0"
              on:click={() => openProject(project.slug)}
              on:keydown={(event) => {
                if (event.key === "Enter" || event.key === " ") openProject(project.slug);
              }}
            >
              <div class="work-image">
                <img src={project.image} alt={`${project.name} landscape preview`} />
              </div>
              <div class="work-content">
                <div>
                  <p class="eyebrow">{project.domain}</p>
                  <h2>{project.name}</h2>
                  <p>{project.description}</p>
                </div>
                <div class="tag-row">
                  {#each project.tags as tag}
                    <span>{tag}</span>
                  {/each}
                </div>
                <p class="outcome"><strong>Outcome:</strong> {project.outcome}</p>
                <a
                  class="website-link"
                  href={project.websiteUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  on:click|stopPropagation
                >
                  View website
                </a>
              </div>
            </div>
          {/each}
        </section>

        <section class="cta-panel compact">
          <h2>Need a similar system?</h2>
          <button class="button primary" type="button" on:click={() => setView("contact")}>
            Start a Project
          </button>
        </section>
      </main>
    {:else if currentView === "project" && activeProject}
      <main class="page-shell project-detail">
        <section class="project-hero">
          <button class="back-link" type="button" on:click={() => setView("work")}>
            Back to Work
          </button>
          <p class="eyebrow">{activeProject.domain}</p>
          <h1>{activeProject.name}</h1>
          <p>{activeProject.description}</p>
          <div class="project-meta">
            <span>Client/domain: {activeProject.domain}</span>
            <span>Period: {activeProject.period}</span>
          </div>
          <div class="tag-row">
            {#each activeProject.tags as tag}
              <span>{tag}</span>
            {/each}
          </div>
          <div class="project-actions">
            <a
              class="website-link"
              href={activeProject.websiteUrl}
              target="_blank"
              rel="noopener noreferrer"
            >
              View website
            </a>
          </div>
        </section>

        <img class="project-cover" src={activeProject.image} alt={`${activeProject.name} cover`} />

        <section class="detail-grid">
          <article>
            <p class="eyebrow">Overview</p>
            <h2>What the business needed</h2>
            <p>{activeProject.overview}</p>
          </article>
          <article>
            <p class="eyebrow">Challenge</p>
            <h2>What was fragmented</h2>
            <p>{activeProject.challenge}</p>
          </article>
          <article>
            <p class="eyebrow">Solution</p>
            <h2>What was built and improved</h2>
            <p>{activeProject.solution}</p>
          </article>
          <article>
            <p class="eyebrow">Outcome</p>
            <h2>What changed</h2>
            <p>{activeProject.outcome}</p>
          </article>
        </section>

        {#if activeProject.highlights}
          <section class="project-highlights">
            <p class="eyebrow">What I did</p>
            <div>
              {#each activeProject.highlights as highlight}
                <article>
                  <h2>{highlight.title}</h2>
                  <p>{highlight.description}</p>
                </article>
              {/each}
            </div>
          </section>
        {/if}

        <section class="services-used">
          <p class="eyebrow">Services involved</p>
          <div class="service-chip-grid">
            {#each activeProject.services as service}
              <span>{service}</span>
            {/each}
          </div>
        </section>

        <section class="system-view">
          <div class="section-heading">
            <p class="eyebrow">System View</p>
            <h2>How the system connects</h2>
          </div>
          <div class="system-diagram" aria-label="System connection diagram">
            <span>Acquisition</span>
            <span>Website/Store</span>
            <span>CRM/Pipeline</span>
            <span>ERP/Operations</span>
            <span>Dashboard/Reporting</span>
            <span>Growth decisions</span>
          </div>
        </section>

        <section class="project-footer-cta">
          <div>
            <p class="eyebrow">Need a similar system?</p>
            <h2>Start a project.</h2>
          </div>
          <div class="project-footer-actions">
            <a
              class="button secondary"
              href={activeProject.websiteUrl}
              target="_blank"
              rel="noopener noreferrer"
            >
              View Website
            </a>
            <button class="button primary" type="button" on:click={() => setView("contact")}>
              Start a Project
            </button>
            {#if nextProject}
              <button class="button secondary" type="button" on:click={() => openProject(nextProject.slug)}>
                Next Project
              </button>
            {/if}
          </div>
        </section>
      </main>
    {:else if currentView === "services"}
      <main class="page-shell">
        <section class="page-hero">
          <p class="eyebrow">Services</p>
          <h1>{profile.services.headline}</h1>
          <p>{profile.services.subheadline}</p>
        </section>

        <section class="service-list">
          {#each profile.services.categories as service, index}
            <article class="service-row">
              <span>{String(index + 1).padStart(2, "0")}</span>
              <div>
                <h2>{service.title}</h2>
                <p>{service.description}</p>
              </div>
              <ul>
                {#each service.includes as item}
                  <li>{item}</li>
                {/each}
              </ul>
            </article>
          {/each}
        </section>

        <section class="engagement-panel">
          <p class="eyebrow">How engagements work</p>
          <div>
            {#each profile.services.engagements as item, index}
              <article>
                <span>{String(index + 1).padStart(2, "0")}</span>
                <p>{item}</p>
              </article>
            {/each}
          </div>
        </section>

        <section class="cta-panel compact">
          <h2>Need clearer growth infrastructure?</h2>
          <button class="button primary" type="button" on:click={() => setView("contact")}>
            Start the Conversation
          </button>
        </section>
      </main>
    {:else if currentView === "about"}
      <main class="page-shell">
        <section class="page-hero about-hero">
          <p class="eyebrow">About</p>
          <h1>{profile.about.headline}</h1>
        </section>

        <section class="about-layout">
          <div class="about-text">
            {#each profile.about.body as paragraph}
              <p>{paragraph}</p>
            {/each}
          </div>
          <img src={profile.images.operations} alt="Operations planning and reporting" />
        </section>

        <section class="proof-grid">
          {#each profile.about.positioning as item}
            <article>
              <p>{item}</p>
            </article>
          {/each}
        </section>

        <section class="thinking-section">
          <div class="section-heading">
            <p class="eyebrow">How I think</p>
            <h2>Performance improves when the operating system gets clearer.</h2>
          </div>
          <div class="thinking-list">
            {#each profile.about.thinking as item}
              <p>{item}</p>
            {/each}
          </div>
        </section>

        <section class="capabilities-section">
          <p class="eyebrow">Capabilities</p>
          <div class="service-chip-grid">
            {#each profile.about.capabilities as capability}
              <span>{capability}</span>
            {/each}
          </div>
        </section>

        <section class="cta-panel compact">
          <h2>Let's connect the systems behind your growth.</h2>
          <button class="button primary" type="button" on:click={() => setView("contact")}>
            Contact Tom
          </button>
        </section>
      </main>
    {:else if currentView === "blog"}
      <main class="page-shell">
        <section class="page-hero">
          <p class="eyebrow">Blog</p>
          <h1>{profile.blog.headline}</h1>
          <p>{profile.blog.subheadline}</p>
        </section>

        <section class="blog-list" aria-label="Blog posts">
          {#each posts as post}
            <button class="blog-card" type="button" on:click={() => openPost(post.slug)}>
              <img src={post.image} alt={`${post.title} article preview`} />
              <div>
                <p class="eyebrow">{post.category} / {post.readTime}</p>
                <h2>{post.title}</h2>
                <p>{post.excerpt}</p>
                <span>{post.date}</span>
              </div>
            </button>
          {/each}
        </section>
      </main>
    {:else if currentView === "post" && activePost}
      <main class="page-shell blog-post-shell">
        <article class="blog-post">
          <button class="back-link" type="button" on:click={() => setView("blog")}>
            Back to Blog
          </button>
          <header class="post-hero">
            <p class="eyebrow">{activePost.category} / {activePost.readTime}</p>
            <h1>{activePost.title}</h1>
            <p>{activePost.excerpt}</p>
            <span>{activePost.date}</span>
          </header>

          <img class="post-cover" src={activePost.image} alt={`${activePost.title} cover`} />

          <div class="post-body">
            {#each activePost.body as section}
              <section>
                <h2>{section.heading}</h2>
                {#each section.paragraphs as paragraph}
                  <p>{paragraph}</p>
                {/each}
              </section>
            {/each}
          </div>
        </article>

        <section class="project-footer-cta">
          <div>
            <p class="eyebrow">Keep reading</p>
            <h2>{nextPost ? nextPost.title : "Back to the blog."}</h2>
          </div>
          <div class="project-footer-actions">
            {#if nextPost}
              <button class="button secondary" type="button" on:click={() => openPost(nextPost.slug)}>
                Next Post
              </button>
            {/if}
            <button class="button primary" type="button" on:click={() => setView("contact")}>
              Start a Project
            </button>
          </div>
        </section>
      </main>
    {:else if currentView === "contact"}
      <main class="page-shell">
        <section class="page-hero">
          <p class="eyebrow">Contact</p>
          <h1>{profile.contact.headline}</h1>
          <p>{profile.contact.subheadline}</p>
        </section>

        <section class="contact-layout">
          <form class="contact-form" on:submit|preventDefault={submitContact}>
            <label>
              Name
              <input bind:value={contactForm.name} placeholder="Your name" required />
            </label>
            <label>
              Email
              <input bind:value={contactForm.email} type="email" placeholder="you@company.com" required />
            </label>
            <label>
              Company
              <input bind:value={contactForm.company} placeholder="Company name" />
            </label>
            <label>
              Website
              <input bind:value={contactForm.website} placeholder="https://example.com" />
            </label>
            <label>
              What do you need help with?
              <select bind:value={contactForm.service}>
                {#each profile.contact.serviceOptions as option}
                  <option>{option}</option>
                {/each}
              </select>
            </label>
            <label>
              Message
              <textarea bind:value={contactForm.message} rows="6" placeholder="Tell me what is fragmented, unclear, manual, or underperforming." required></textarea>
            </label>
            {#if contactStatus}
              <p class={`form-status ${contactStatusType}`}>{contactStatus}</p>
            {/if}
            <button class="button primary full" type="submit" disabled={isSubmittingContact}>
              {isSubmittingContact ? "Sending..." : "Start the conversation"}
            </button>
          </form>

          <aside class="contact-aside">
            <img src={profile.images.brand} alt="Strategy conversation" />
            <div class="contact-details">
              {#each profile.contact.details as detail}
                <article>
                  <p>{detail.label}</p>
                  <strong>{detail.value}</strong>
                </article>
              {/each}
            </div>
          </aside>
        </section>
      </main>
    {/if}

    <footer class="footer">
      <div>
        <h2>{profile.brand.name}</h2>
        <p>{profile.brand.summary}</p>
        <a class="footer-download" href="/portfolio.md" download="Tom-Ogolla-Portfolio.md">
          Download portfolio
        </a>
      </div>
      <div>
        <p class="eyebrow">Navigate</p>
        <div class="footer-links">
          <button type="button" on:click={() => setView("work")}>Work</button>
          <button type="button" on:click={() => setView("services")}>Services</button>
          <button type="button" on:click={() => setView("about")}>About</button>
          <button type="button" on:click={() => setView("blog")}>Blog</button>
          <button type="button" on:click={() => setView("contact")}>Contact</button>
        </div>
      </div>
      <div>
        <p class="eyebrow">Newsletter</p>
        <p>Get practical notes on customer experience, acquisition, Shopify, CRM, ERP, and reporting.</p>
        <form class="newsletter-form" on:submit|preventDefault={submitNewsletter}>
          <label>
            <span>Email address</span>
            <input
              bind:value={newsletterEmail}
              type="email"
              placeholder="you@company.com"
              required
            />
          </label>
          {#if newsletterStatus}
            <p class={`newsletter-status ${newsletterStatusType}`}>{newsletterStatus}</p>
          {/if}
          <button type="submit" disabled={isSubmittingNewsletter}>
            {isSubmittingNewsletter ? "Subscribing..." : "Subscribe"}
          </button>
        </form>
      </div>
      <div>
        <p class="eyebrow">Contact</p>
        <p>{profile.brand.email}</p>
        <p>{profile.brand.location}</p>
      </div>
    </footer>
  </div>
{/if}

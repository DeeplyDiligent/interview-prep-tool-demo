---
marp: true
theme: default
paginate: true
---

<style>
section {
  font-size: 23px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

h1, h2, h3, strong {
  color: white;
}

/* ================================ */
/* HERO COMPONENTS */
/* ================================ */

.hero {
  text-align: center;
  padding: 60px 20px;
}

.hero h1 {
  font-size: 50px;
  margin-bottom: 20px;
}

.hero-subtitle {
  font-size: 1.3em;
  font-weight: 400;
  margin: 0;
  color: #FFD700;
}

/* ================================ */
/* CARD COMPONENTS */
/* ================================ */

.card {
  background: rgba(255, 255, 255, 0.15);
  border-radius: 15px;
  padding: 30px;
  margin: 25px auto;
  max-width: 800px;
  box-shadow: 0 0 20px rgba(161, 161, 161, 0.3);
}

.card-secondary {
  background: rgba(255, 255, 255, 0.1);
  border-left: 4px solid #9D8FFF;
  padding: 20px;
  margin: 15px 0;
  border-radius: 8px;
}

/* ================================ */
/* CALLOUT COMPONENTS */
/* ================================ */

.callout {
  background: rgba(0, 0, 0, 0.2);
  border-left: 5px solid;
  padding: 15px 20px;
  margin: 15px 0;
  border-radius: 8px;
}

.callout-warning {
  border-left-color: #FF6B6B;
}

.callout-success {
  border-left-color: #4ECDC4;
}

.callout-info {
  border-left-color: #9D8FFF;
}

.callout-title {
  font-size: 1.1em;
  font-weight: bold;
  color: #FFD700;
  margin-bottom: 5px;
}

.callout-content {
  font-size: 0.9em;
  line-height: 1.4;
  opacity: 0.95;
}

/* ================================ */
/* HIGHLIGHT COMPONENTS */
/* ================================ */

.highlight-box {
  border: 3px solid #FFD700;
  border-radius: 15px;
  padding: 25px;
  background: rgba(255, 215, 0, 0.15);
  margin: 15px 0;
  box-shadow: 0 0 25px rgba(255, 215, 0, 0.4);
}

.emphasis-bar {
  background: rgba(255, 107, 107, 0.3);
  border: 2px solid #FF6B6B;
  border-radius: 10px;
  padding: 20px;
  margin-top: 25px;
  font-size: 1em;
}

.emphasis-bar strong {
  color: #FFD700;
  font-size: 1.1em;
}

/* ================================ */
/* GRID LAYOUTS */
/* ================================ */

.grid-2col {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
  margin-top: 20px;
}

.grid-3col {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 20px;
  margin-top: 20px;
}

.grid-item {
  background: rgba(255, 255, 255, 0.1);
  padding: 15px;
  border-radius: 8px;
  border-left: 3px solid #9D8FFF;
}

/* ================================ */
/* METRICS & STATS */
/* ================================ */

.metric-container {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 10px;
}

.metric-box {
  background: rgba(255, 215, 0, 0.2);
  border: 2px solid #FFD700;
  border-radius: 12px;
  padding: 12px 18px;
  text-align: center;
  flex: 1 1 auto;
  min-width: 200px;
}

.metric-box .stat {
  display: block;
  font-size: 1.8em;
  margin-bottom: 5px;
}

.metric-box .metric-label {
  font-size: 0.85em;
  line-height: 1.3;
}

.stat {
  font-size: 1.6em;
  font-weight: bold;
  color: #FFD700;
  line-height: 1;
}

/* ================================ */
/* TEXT UTILITIES */
/* ================================ */

.accent {
  color: #FFD700;
  font-weight: bold;
}

.tagline {
  font-style: italic;
  font-size: 0.85em;
  opacity: 0.85;
  margin-top: 10px;
}

</style>

# Component Library
*Reusable Marp presentation components*

This is a repository of styled components for creating consistent, professional presentations. Copy the styles above and use the components below.

---

# Hero Components

<div class="hero">
<h1>Hero Title</h1>
<div class="hero-subtitle">Your subtitle or tagline here</div>
</div>

**Usage:**
```html
<div class="hero">
<h1>Hero Title</h1>
<div class="hero-subtitle">Subtitle</div>
</div>
```

---

# Card Components

<div class="card">

### Standard Card
Main content with elevated appearance and shadow effect

</div>

<div class="card-secondary">

### Secondary Card
Lighter card with accent border for supporting content

</div>

**Usage:**
```html
<div class="card">Content</div>
<div class="card-secondary">Content</div>
```

---

# Callout Components

<div class="callout callout-warning">
<div class="callout-title">Warning Callout</div>
<div class="callout-content">For problems, risks, or important alerts</div>
</div>

<div class="callout callout-success">
<div class="callout-title">Success Callout</div>
<div class="callout-content">For positive outcomes or achievements</div>
</div>

<div class="callout callout-info">
<div class="callout-title">Info Callout</div>
<div class="callout-content">For general information or notes</div>
</div>

---

# Highlight Components

<div class="highlight-box">

### Highlight Box
Draw maximum attention to critical content with golden border and glow effect

</div>

<div class="emphasis-bar">
<strong>Emphasis Bar:</strong> Perfect for key takeaways or results
</div>

---

# Grid Layouts

<div class="grid-2col">

<div class="grid-item">
Column 1
</div>

<div class="grid-item">
Column 2
</div>

</div>

<div class="grid-3col">

<div class="grid-item">
Column 1
</div>

<div class="grid-item">
Column 2
</div>

<div class="grid-item">
Column 3
</div>

</div>

---

# Metrics & Stats

<div class="metric-container">

<div class="metric-box">
<span class="stat">42%</span>
<div class="metric-label">Metric description</div>
</div>

<div class="metric-box">
<span class="stat">2.5x</span>
<div class="metric-label">Another metric</div>
</div>

<div class="metric-box">
<span class="stat">99%</span>
<div class="metric-label">Success rate</div>
</div>

</div>

Inline: <span class="stat">150+</span> for emphasis within text

---

# Text Utilities

Use <span class="accent">accent text</span> to highlight key terms

<div class="tagline">
Add taglines or italicized notes for additional context
</div>

**Available utility classes:**
- `.accent` - Golden, bold emphasis
- `.stat` - Large golden numbers
- `.tagline` - Subtle italic text

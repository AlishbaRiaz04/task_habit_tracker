// Use the theme's text and border colours so charts stay readable in dark mode
const styles = getComputedStyle(document.body);
Chart.defaults.color = styles.getPropertyValue("--text-dark").trim();
Chart.defaults.borderColor = styles.getPropertyValue("--beige").trim();

/**
 * "Report a mistake" page:
 * - Fills in the school from the link on its page (?school=Name)
 * - Sends the form in the background, so nothing people wrote is lost if it fails
 */
const form = document.getElementById("report-form") as HTMLFormElement;
const schoolInput = document.getElementById("report-school") as HTMLInputElement;
const status = document.getElementById("report-status") as HTMLElement;

const school = new URLSearchParams(location.search).get("school");
if (school && !schoolInput.value) schoolInput.value = school.slice(0, schoolInput.maxLength);

let sending = false;

async function send(): Promise<boolean> {
  const data = new FormData(form);
  // The page moves on by itself, and a blank email address isn't one to reply to.
  data.delete("redirect");
  if (!data.get("email")) data.delete("email");
  try {
    const response = await fetch(form.action, {
      method: "POST",
      headers: { Accept: "application/json" },
      body: data,
      signal: AbortSignal.timeout(20_000),
    });
    return response.ok && (await response.json()).success === true;
  } catch {
    return false;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (sending) return;
  sending = true;
  status.textContent = "Sending your report…";
  if (await send()) {
    form.reset();
    location.assign("/report/thanks/");
  } else {
    status.textContent =
      "Your report didn't send. What you wrote is still here, so please try again in a few minutes.";
  }
  sending = false;
});

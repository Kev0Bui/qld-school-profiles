/**
 * Where reports from the "Report a mistake" page go. Web3Forms emails them to the address
 * the access key was made with. The key is meant to be public, but that address isn't:
 * keep it out of this repo.
 */
export const REPORT_FORM_URL = "https://api.web3forms.com/submit";
export const REPORT_FORM_KEY = "76d067f1-4487-4253-a7e4-855e38f00fde";

/** The report page, with the school already filled in. */
export function reportUrl(schoolName: string): string {
  return `/report/?school=${encodeURIComponent(schoolName)}`;
}

import { Building2, Globe, Mail, Phone, UserRound } from "lucide-react";
import { fileToDataUrl, whatsappFromPhone } from "../lib";
import { Field, ImageDrop, Input, Section } from "./ui";

export default function AgentPanel({ contact, setContact, listedContact }) {
  const set = (key) => (e) => {
    const value = e.target.value;
    setContact((c) => ({
      ...c,
      [key]: value,
      ...(key === "phone" ? { whatsapp_link: whatsappFromPhone(value) } : {}),
    }));
  };
  const setImage = (key, maxSize) => async (file) => {
    const url = await fileToDataUrl(file, maxSize);
    setContact((c) => ({ ...c, [key]: url }));
  };

  const canUseListed =
    listedContact && (listedContact.name || listedContact.agency_name) && listedContact.name !== contact.name;

  return (
    <Section step={4} title="Agent & agency" subtitle="Saved on this device for your next brochure.">
      {canUseListed && (
        <button
          type="button"
          onClick={() =>
            setContact((c) => ({
              ...c,
              ...Object.fromEntries(Object.entries(listedContact).filter(([, v]) => v)),
            }))
          }
          className="mb-4 w-full rounded-xl border border-stone-200 bg-stone-50 px-3.5 py-2.5 text-left text-[12.5px] text-stone-600 transition hover:border-stone-300 hover:bg-stone-100"
        >
          Listing shows <b className="text-ink">{listedContact.name || listedContact.agency_name}</b>. Use these details?
        </button>
      )}

      <div className="flex items-start gap-4">
        <div className="flex flex-col items-center gap-1.5">
          <ImageDrop
            round
            value={contact.headshot}
            onFile={setImage("headshot", 600)}
            onClear={() => setContact((c) => ({ ...c, headshot: "" }))}
            label="Photo"
          />
          <span className="text-[11px] text-stone-400">Headshot</span>
        </div>
        <div className="grid flex-1 gap-3">
          <Field label="Name">
            <Input icon={UserRound} value={contact.name} onChange={set("name")} placeholder="Sofia Marin" />
          </Field>
          <Field label="Phone" hint="WhatsApp link is added automatically">
            <Input icon={Phone} value={contact.phone} onChange={set("phone")} placeholder="+971 50 123 4567" />
          </Field>
        </div>
      </div>

      <div className="mt-3 grid gap-3">
        <Field label="Email">
          <Input icon={Mail} type="email" value={contact.email} onChange={set("email")} placeholder="sofia@agency.com" />
        </Field>
        <div className="grid grid-cols-2 gap-3">
          <Field label="Agency">
            <Input icon={Building2} value={contact.agency_name} onChange={set("agency_name")} placeholder="Meridian Estates" />
          </Field>
          <Field label="Website">
            <Input icon={Globe} value={contact.agency_website} onChange={set("agency_website")} placeholder="agency.com" />
          </Field>
        </div>
        <Field label="Agency logo" hint="PNG with transparency looks best">
          <ImageDrop
            contain
            value={contact.agency_logo}
            onFile={setImage("agency_logo", 800)}
            onClear={() => setContact((c) => ({ ...c, agency_logo: "" }))}
            label="Upload logo"
          />
        </Field>
      </div>
    </Section>
  );
}

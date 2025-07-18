export default function ContactInfoSection({ contact, setContact }) {
  const handleChange = (e) => {
    const { name, value } = e.target;
    setContact((prev) => ({ ...prev, [name]: value }));
  };

  const handleImageUpload = (e, field) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setContact((prev) => ({ ...prev, [field]: reader.result }));
      };
      reader.readAsDataURL(file);
    }
  };

  return (
    <div className="border rounded-lg p-6 mb-8 shadow-sm bg-white max-w-3xl mx-auto">
      <h2 className="text-lg font-semibold mb-4">Contact Info (optional)</h2>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-4">
        {/* Headshot */}
        <div className="col-span-1">
          <label className="block mb-1 text-sm font-medium">Upload Agent Headshot</label>
          <input
            type="file"
            accept="image/*"
            onChange={(e) => handleImageUpload(e, "headshot")}
            className="w-full border rounded p-2"
          />
        </div>

        {/* Agent Name */}
        <div className="col-span-1">
          <label className="block mb-1 text-sm font-medium">Agent Name</label>
          <input
            type="text"
            name="name"
            value={contact.name}
            onChange={handleChange}
            className="w-full border rounded p-2"
          />
        </div>

        {/* Agent Phone */}
        <div className="col-span-1">
          <label className="block mb-1 text-sm font-medium">Phone Number</label>
          <input
            type="text"
            name="phone"
            value={contact.phone}
            onChange={handleChange}
            className="w-full border rounded p-2"
          />
        </div>

        {/* Agent Email */}
        <div className="col-span-1">
          <label className="block mb-1 text-sm font-medium">Email</label>
          <input
            type="email"
            name="email"
            value={contact.email}
            onChange={handleChange}
            className="w-full border rounded p-2"
          />
        </div>

        {/* Agency Logo */}
        <div className="col-span-1">
          <label className="block mb-1 text-sm font-medium">Upload Agency Logo</label>
          <input
            type="file"
            accept="image/*"
            onChange={(e) => handleImageUpload(e, "agency_logo")}
            className="w-full border rounded p-2"
          />
        </div>

        {/* Agency Name */}
        <div className="col-span-1">
          <label className="block mb-1 text-sm font-medium">Agency Name</label>
          <input
            type="text"
            name="agency_name"
            value={contact.agency_name}
            onChange={handleChange}
            className="w-full border rounded p-2"
          />
        </div>

        {/* Agency Website */}
        <div className="col-span-full">
          <label className="block mb-1 text-sm font-medium">Agency Website</label>
          <input
            type="text"
            name="agency_website"
            value={contact.agency_website}
            onChange={handleChange}
            className="w-full border rounded p-2"
          />
        </div>
      </div>
    </div>
  );
}

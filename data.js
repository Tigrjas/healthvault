const data = {
  profile: {
    name: "Jane Smith",
    dob: "1991-04-15",
    bloodType: "O+",
    insurance: "BlueCross #4829-X",
    emergencyContact: "John Smith",
    emergencyPhone: "(555) 010-2233",
  },

  appointments: [
    {
      id: 1,
      title: "Annual Physical",
      doctor: "Dr. Patel",
      specialty: "General Practice",
      date: "2026-03-10",
      time: "10:00 AM",
    },
  ],

  conditions: [
    { id: 1, name: "Hypertension",       diagnosed: "Jan 2022", status: "Chronic"  },
    { id: 2, name: "Seasonal Allergies", diagnosed: "Mar 2018", status: "Managed"  },
  ],

  medications: [
    { id: 1, name: "Lisinopril",  detail: "10mg · Once daily · Dr. Patel", status: "Active"      },
    { id: 2, name: "Cetirizine",  detail: "10mg · As needed",               status: "Active"      },
    { id: 3, name: "Vitamin D3",  detail: "2000 IU · Once daily",           status: "Supplement"  },
  ],
};

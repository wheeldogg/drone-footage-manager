# SkyView Drone Photography Website

A professional, responsive website for your drone photography business.

## How to Run

1. **Direct Opening**: Simply double-click the `index.html` file to open it in your browser.

2. **Local Server** (Recommended for testing):
   ```bash
   cd drone-website
   python3 -m http.server 8000
   ```
   Then visit: http://localhost:8000

3. **Deployment Options**:
   - **GitHub Pages**: Upload to a GitHub repository and enable GitHub Pages
   - **Netlify**: Drag and drop the folder at netlify.com
   - **Vercel**: Deploy with `vercel` CLI or through their dashboard
   - **Traditional Hosting**: Upload files to any web hosting provider via FTP

## Customization Guide

### 1. Business Information
Edit the following in `index.html`:
- Line 51: Change "SkyView Drone Photography" to your business name
- Lines 289-297: Update contact details (phone, email, location)
- Lines 428-430: Update footer copyright and certifications

### 2. Images
Replace placeholder images (lines 219-254):
- Add your actual drone photos to the `images` folder
- Update `src` attributes to point to your images
- Recommended sizes: 800x600px for gallery, optimized for web

### 3. Services & Pricing
Edit services section (lines 260-339):
- Modify service names, descriptions, and prices
- Add or remove service cards as needed

### 4. Colors & Branding
Main color scheme is defined in CSS (lines 73-90):
- Primary color: `#3498db` (blue) - change to match your brand
- Update gradient colors in hero section (line 102)

### 5. Form Handling
Currently shows an alert on submission (line 477-485).
To make it functional, you can:
- Use a service like Formspree.io (free tier available)
- Connect to EmailJS for email notifications
- Integrate with a backend server

#### Example Formspree Integration:
Replace line 412 with:
```html
<form id="bookingForm" action="https://formspree.io/f/YOUR_FORM_ID" method="POST">
```

### 6. Social Media Links
Update social media URLs (lines 436-455):
- Replace `href="#"` with your actual social media profiles
- Remove any platforms you don't use

## File Structure
```
drone-website/
├── index.html        # Main website file (all-in-one)
├── README.md         # This file
├── images/           # Your drone photos go here
├── css/              # (Optional) External stylesheets
└── js/               # (Optional) External JavaScript
```

## Features
- Fully responsive design (mobile, tablet, desktop)
- Smooth scrolling navigation
- Interactive image gallery with modal view
- Contact/booking form
- Services showcase with pricing
- Professional animations
- SEO-friendly structure

## Browser Compatibility
Works on all modern browsers:
- Chrome, Firefox, Safari, Edge
- Mobile browsers (iOS Safari, Chrome Mobile)

## Performance Tips
1. Optimize images before uploading (use TinyPNG or similar)
2. Keep image files under 500KB each
3. Use WebP format for better compression if possible
4. Consider lazy loading for gallery images if you have many photos

## Need Help?
- For deployment help: Check platform-specific docs (Netlify, Vercel, etc.)
- For customization: Basic HTML/CSS knowledge helpful
- For form backend: Look into Formspree, EmailJS, or Netlify Forms

## License
Feel free to customize and use for your business!
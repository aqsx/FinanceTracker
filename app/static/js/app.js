console.log('Finance Tracker loaded');

// Prevent double-submit on all forms
document.addEventListener('submit', function (e) {
	const form = e.target;
	const submitters = form.querySelectorAll('button[type="submit"], input[type="submit"]');
	submitters.forEach(btn => btn.disabled = true);
	setTimeout(() => {
		submitters.forEach(btn => btn.disabled = false);
	}, 3000);
});
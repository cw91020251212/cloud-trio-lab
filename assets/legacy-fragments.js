// Preserve pre-upgrade bookmarks to sections of the original seven lessons.
const originalSections = new Set('story parts journey choose need-picker answer-title answer-stack answer-text steps examples mistakes words recap sources share-button share-status'.split(' '));
if (originalSections.has(location.hash.slice(1))) location.replace('classic/' + location.hash);

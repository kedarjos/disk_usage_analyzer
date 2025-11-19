/**
 * Disk Analyzer Web Application - Main JavaScript
 * 
 * Copyright (c) 2025 Kedar Joshi
 * Licensed under the MIT License
 */

let currentPath = '';
let pathHistory = [];
let extensionFilter = null;
let extensionsData = [];
let currentSort = { column: 'size', direction: 'desc' };

// Theme Management
function toggleTheme() {
    const html = document.documentElement;
    const currentTheme = html.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    const icon = document.getElementById('theme-icon');
    const label = document.getElementById('theme-label');
    
    html.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    
    // Update icon and label
    if (newTheme === 'dark') {
        icon.className = 'bi bi-moon-fill';
        label.textContent = 'Dark';
    } else {
        icon.className = 'bi bi-sun-fill';
        label.textContent = 'Light';
    }
}

// Initialize theme from localStorage or system preference
function initTheme() {
    const savedTheme = localStorage.getItem('theme');
    const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const theme = savedTheme || (systemPrefersDark ? 'dark' : 'light');
    const icon = document.getElementById('theme-icon');
    const label = document.getElementById('theme-label');
    
    document.documentElement.setAttribute('data-theme', theme);
    
    if (theme === 'dark') {
        icon.className = 'bi bi-moon-fill';
        label.textContent = 'Dark';
    } else {
        icon.className = 'bi bi-sun-fill';
        label.textContent = 'Light';
    }
}

// Format size with appropriate badge
function formatSizeBadge(sizeMb) {
    let sizeClass = 'size-small';
    let sizeText;
    
    if (sizeMb >= 1024) {
        // Convert to GB for large sizes
        const sizeGb = sizeMb / 1024;
        sizeText = `${sizeGb.toFixed(2)} GB`;
        sizeClass = 'size-large';
    } else if (sizeMb > 100) {
        sizeText = `${sizeMb.toFixed(2)} MB`;
        sizeClass = 'size-large';
    } else if (sizeMb > 10) {
        sizeText = `${sizeMb.toFixed(2)} MB`;
        sizeClass = 'size-medium';
    } else {
        sizeText = `${sizeMb.toFixed(2)} MB`;
    }
    
    return `<span class="size-badge ${sizeClass}">${sizeText}</span>`;
}

// Format number with commas
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

// Format size (MB to GB if needed)
function formatSize(sizeMb) {
    if (sizeMb >= 1024) {
        return `${(sizeMb / 1024).toFixed(2)} GB`;
    }
    return `${sizeMb.toFixed(2)} MB`;
}

// Load metadata
async function loadMetadata() {
    try {
        const response = await fetch('/api/metadata');
        const data = await response.json();
        
        document.getElementById('root-directory').textContent = data.root_directory || 'N/A';
        document.getElementById('total-files').textContent = formatNumber(data.total_files || 0);
        document.getElementById('total-dirs').textContent = formatNumber(data.total_directories || 0);
        const totalSizeMb = data.total_size_mb || 0;
        document.getElementById('total-size').textContent = formatSize(totalSizeMb);
        document.getElementById('scan-time').textContent = data.scan_duration || '-';
        
        // Update label based on size
        const sizeCard = document.querySelector('#total-size').closest('.stat-card');
        const sizeLabel = sizeCard.querySelector('.stat-label');
        sizeLabel.textContent = 'Total Size';
        
        if (data.timestamp) {
            const date = new Date(data.timestamp);
            document.getElementById('timestamp').textContent = date.toLocaleString();
        }
    } catch (error) {
        console.error('Error loading metadata:', error);
    }
}

// Load directory contents
async function loadDirectory(path = '') {
    try {
        const container = document.getElementById('file-list-container');
        container.innerHTML = `
            <div class="loading">
                <div class="spinner-border text-primary" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <p class="mt-3">Loading directory contents...</p>
            </div>
        `;

        const response = await fetch(`/api/directory?path=${encodeURIComponent(path)}`);
        const data = await response.json();

        currentPath = data.path;
        document.getElementById('current-path').textContent = data.path;

        // Show/hide back button
        const backBtn = document.getElementById('back-btn');
        if (pathHistory.length > 0) {
            backBtn.style.display = 'inline-flex';
        } else {
            backBtn.style.display = 'none';
        }

        if (data.children.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="bi bi-inbox"></i>
                    <p>This directory is empty</p>
                </div>
            `;
            return;
        }

        let html = '<div class="file-list">';
        
        data.children.forEach(item => {
            const isDir = item.type === 'directory';
            const icon = isDir ? 'bi-folder-fill' : 'bi-file-earmark-text';
            const iconClass = isDir ? 'directory' : 'file';
            const itemClass = isDir ? 'file-item directory' : 'file-item';
            
            let metaInfo = '';
            if (isDir) {
                const totalItems = item.file_count + item.dir_count;
                metaInfo = `${item.file_count} files, ${item.dir_count} folders`;
            } else {
                metaInfo = 'File';
            }

            html += `
                <div class="${itemClass}" ${isDir ? `onclick="navigateToDirectory('${item.path}')"` : ''}>
                    <div class="file-icon ${iconClass}">
                        <i class="bi ${icon}"></i>
                    </div>
                    <div class="file-info">
                        <div class="file-name">${item.name}</div>
                        <div class="file-meta">${metaInfo}</div>
                    </div>
                    <div class="file-size">
                        ${formatSizeBadge(item.size_mb)}
                    </div>
                </div>
            `;
        });

        html += '</div>';
        container.innerHTML = html;

    } catch (error) {
        console.error('Error loading directory:', error);
        document.getElementById('file-list-container').innerHTML = `
            <div class="empty-state">
                <i class="bi bi-exclamation-triangle"></i>
                <p>Error loading directory contents</p>
            </div>
        `;
    }
}

// Navigate to directory
function navigateToDirectory(path) {
    pathHistory.push(currentPath);
    loadDirectory(path);
}

// Go back to previous directory
function goBack() {
    if (pathHistory.length > 0) {
        const previous = pathHistory.pop();
        
        if (typeof previous === 'string') {
            // Old-style: just a path string
            loadDirectory(previous);
        } else if (previous.type === 'extension-overview') {
            // Go back to extension overview
            loadDirectoryGroups(previous.extension);
        } else if (previous.type === 'extension-directory') {
            // Go back to previous directory in extension filter
            loadExtensionDirectory(previous.extension, previous.path);
        } else {
            // Default: normal directory navigation
            loadDirectory(previous);
        }
    } else {
        // No history - go back to main view (reset filter)
        resetFilter();
    }
}

// Load extensions data
async function loadExtensions() {
    try {
        const response = await fetch('/api/extensions');
        extensionsData = await response.json();
        
        // Add average size to each extension
        extensionsData.forEach(ext => {
            ext.average_size = ext.total_size_mb / ext.file_count;
        });
        
        renderExtensionsTable();
    } catch (error) {
        console.error('Error loading extensions:', error);
    }
}

// Render extensions table
function renderExtensionsTable() {
    const tbody = document.getElementById('extensions-body');
    
    if (extensionsData.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="text-center">No files found</td></tr>';
        return;
    }
    
    let html = '';
    extensionsData.forEach(ext => {
        const avgSize = ext.average_size;
        const extClass = getExtensionClass(ext.extension);
        
        html += `
            <tr onclick="filterByExtension('${ext.extension}')" data-extension="${ext.extension}">
                <td>
                    <span class="extension-badge ${extClass}">${ext.extension}</span>
                </td>
                <td>${formatNumber(ext.file_count)}</td>
                <td>${formatSize(ext.total_size_mb)}</td>
                <td>${formatSize(avgSize)}</td>
            </tr>
        `;
    });
    
    tbody.innerHTML = html;
}

// Sort extensions table
function sortExtensions(column) {
    // Update sort direction
    if (currentSort.column === column) {
        currentSort.direction = currentSort.direction === 'asc' ? 'desc' : 'asc';
    } else {
        currentSort.column = column;
        currentSort.direction = column === 'extension' ? 'asc' : 'desc';
    }

    // Sort data
    extensionsData.sort((a, b) => {
        let valA, valB;
        
        switch(column) {
            case 'extension':
                valA = a.extension.toLowerCase();
                valB = b.extension.toLowerCase();
                break;
            case 'count':
                valA = a.file_count;
                valB = b.file_count;
                break;
            case 'size':
                valA = a.total_size_mb;
                valB = b.total_size_mb;
                break;
            case 'average':
                valA = a.average_size;
                valB = b.average_size;
                break;
        }

        if (valA < valB) return currentSort.direction === 'asc' ? -1 : 1;
        if (valA > valB) return currentSort.direction === 'asc' ? 1 : -1;
        return 0;
    });

    // Update sort indicators
    document.querySelectorAll('.sort-indicator').forEach(el => el.textContent = '');
    const indicator = currentSort.direction === 'asc' ? '↑' : '↓';
    document.getElementById(`sort-${column}`).textContent = indicator;

    // Re-render table
    renderExtensionsTable();
}

// Get extension class for styling
function getExtensionClass(ext) {
    const codeExts = ['.py', '.js', '.java', '.cpp', '.c', '.h', '.cs', '.php', '.rb', '.go', '.rs'];
    const dataExts = ['.json', '.xml', '.csv', '.sql', '.yaml', '.yml'];
    const mediaExts = ['.jpg', '.jpeg', '.png', '.gif', '.mp4', '.mp3', '.wav', '.avi', '.mov'];
    const docExts = ['.pdf', '.doc', '.docx', '.txt', '.md', '.html', '.css'];
    const archiveExts = ['.zip', '.tar', '.gz', '.rar', '.7z'];
    
    if (codeExts.includes(ext)) return 'ext-code';
    if (dataExts.includes(ext)) return 'ext-data';
    if (mediaExts.includes(ext)) return 'ext-media';
    if (docExts.includes(ext)) return 'ext-document';
    if (archiveExts.includes(ext)) return 'ext-archive';
    return 'ext-other';
}

// Filter files by extension - show directory distribution first
function filterByExtension(extension) {
    extensionFilter = extension;
    currentExtension = extension;
    showingDirectoryGroups = true;
    
    // Switch to explorer tab
    switchTab('explorer');
    
    // Show filter info
    document.getElementById('filter-info').classList.add('active');
    document.getElementById('filter-text').textContent = `Extension: ${extension} - Directory Distribution`;
    document.getElementById('reset-btn').style.display = 'inline-flex';
    
    // Highlight selected extension in table
    document.querySelectorAll('.extension-table tbody tr').forEach(row => {
        row.classList.remove('selected');
    });
    document.querySelector(`tr[data-extension="${extension}"]`)?.classList.add('selected');
    
    // Reset path history for extension filtering
    pathHistory = [];
    
    // Load directory groups for extension
    loadDirectoryGroups(extension);
}

// Load directory groups for extension
async function loadDirectoryGroups(extension) {
    const container = document.getElementById('file-list-container');
    
    // Show loading state
    container.innerHTML = `
        <div class="loading">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
            <p class="mt-3">Loading directory distribution for ${extension} files...</p>
        </div>
    `;
    
    // Get extension data
    const extData = extensionsData.find(e => e.extension === extension);
    
    if (!extData || extData.directories.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="bi bi-inbox"></i>
                <p>No files found with extension ${extension}</p>
            </div>
        `;
        return;
    }

    document.getElementById('current-path').textContent = `Extension: ${extension} - ${extData.file_count} files in ${extData.directories.length} directories`;
    document.getElementById('back-btn').style.display = 'inline-flex';

    let html = '<div class="file-list">';
    
    extData.directories.forEach((dir, index) => {
        html += `
            <div class="directory-group" data-extension="${extension}" data-directory="${encodeURIComponent(dir.directory)}" data-index="${index}">
                <div class="directory-group-header" onclick="expandDirectoryGroup(event, '${extension}', '${encodeURIComponent(dir.directory)}', ${index})">
                    <div class="directory-path">
                        <i class="bi bi-folder"></i> ${dir.directory}
                    </div>
                    <div class="directory-stats">
                        <span><i class="bi bi-file-earmark"></i> ${dir.file_count} files</span>
                        <span><i class="bi bi-hdd"></i> ${formatSize(dir.total_size_mb)}</span>
                    </div>
                </div>
                <div class="directory-group-body" id="dir-group-${index}">
                    <div class="text-center p-3 text-muted">
                        <small>Click to load files...</small>
                    </div>
                </div>
            </div>
        `;
    });

    html += '</div>';
    container.innerHTML = html;
}

// Expand/collapse directory group - navigate into directory with extension filter
async function expandDirectoryGroup(event, extension, encodedDirectory, index) {
    event.stopPropagation();
    const directory = decodeURIComponent(encodedDirectory);
    
    // Add current state to history
    pathHistory.push({
        type: 'extension-overview',
        extension: extension
    });
    
    // Load the directory with extension filter
    loadExtensionDirectory(extension, directory);
}

// Load directory contents filtered by extension
async function loadExtensionDirectory(extension, path = '') {
    try {
        console.log(`Loading extension directory: extension=${extension}, path=${path}`);
        const container = document.getElementById('file-list-container');
        container.innerHTML = `
            <div class="loading">
                <div class="spinner-border text-primary" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <p class="mt-3">Loading directory contents...</p>
            </div>
        `;
        
        const url = `/api/extension-directory/${encodeURIComponent(extension)}?path=${encodeURIComponent(path)}`;
        console.log(`Fetching: ${url}`);
        const response = await fetch(url);
        const data = await response.json();
        console.log(`Response data:`, data);
        
        currentPath = data.path;
        document.getElementById('current-path').textContent = `${extension} files in: ${data.path || '/'}`;
        document.getElementById('filter-text').textContent = `Extension: ${extension}`;
        
        // Show back button
        document.getElementById('back-btn').style.display = 'inline-flex';
        
        console.log(`Found ${data.children.length} children`);
        if (data.children.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="bi bi-inbox"></i>
                    <p>No ${extension} files in this directory</p>
                </div>
            `;
            return;
        }
        
        let html = '<div class="file-list">';
        
        data.children.forEach(item => {
            const isDir = item.type === 'directory';
            const icon = isDir ? 'bi-folder-fill' : 'bi-file-earmark-text';
            const iconClass = isDir ? 'directory' : 'file';
            const itemClass = isDir ? 'file-item directory' : 'file-item';
            
            let metaInfo = '';
            if (isDir) {
                metaInfo = `${item.file_count} ${extension} files`;
            } else {
                metaInfo = 'File';
            }
            
            const clickHandler = isDir ? `onclick="navigateToExtensionDirectory('${extension}', '${item.path}')"` : '';
            
            html += `
                <div class="${itemClass}" ${clickHandler}>
                    <div class="file-icon ${iconClass}">
                        <i class="bi ${icon}"></i>
                    </div>
                    <div class="file-info">
                        <div class="file-name">${item.name}</div>
                        <div class="file-meta">${metaInfo}</div>
                    </div>
                    <div class="file-size">
                        ${formatSizeBadge(item.size_mb)}
                    </div>
                </div>
            `;
        });
        
        html += '</div>';
        container.innerHTML = html;
        
    } catch (error) {
        console.error('Error loading extension directory:', error);
        document.getElementById('file-list-container').innerHTML = `
            <div class="empty-state">
                <i class="bi bi-exclamation-triangle"></i>
                <p>Error loading directory contents</p>
            </div>
        `;
    }
}

// Navigate to directory within extension filter
function navigateToExtensionDirectory(extension, path) {
    pathHistory.push({
        type: 'extension-directory',
        extension: extension,
        path: currentPath
    });
    loadExtensionDirectory(extension, path);
}

// Old expand function - keeping for backwards compatibility but now unused
async function expandDirectoryGroupOld(event, extension, encodedDirectory, index) {
    event.stopPropagation();
    const group = event.currentTarget.closest('.directory-group');
    const body = document.getElementById(`dir-group-${index}`);
    
    // Toggle expanded state
    const isExpanded = group.classList.contains('expanded');
    
    if (isExpanded) {
        group.classList.remove('expanded');
        return;
    }
    
    // Check if files are already loaded
    if (body.dataset.loaded === 'true') {
        group.classList.add('expanded');
        return;
    }
    
    // Load files on-demand
    try {
        body.innerHTML = `
            <div class="text-center p-3">
                <div class="spinner-border spinner-border-sm text-primary" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <small class="d-block mt-2 text-muted">Loading files...</small>
            </div>
        `;
        
        const directory = decodeURIComponent(encodedDirectory);
        const response = await fetch(`/api/extension-files/${encodeURIComponent(extension)}?directory=${encodeURIComponent(directory)}`);
        const data = await response.json();
        
        if (data.files && data.files.length > 0) {
            body.innerHTML = data.files.map(file => `
                <div class="file-item" style="margin-bottom: 0.5rem;">
                    <div class="file-icon file">
                        <i class="bi bi-file-earmark-text"></i>
                    </div>
                    <div class="file-info">
                        <div class="file-name">${file.name}</div>
                        <div class="file-meta">${file.path}</div>
                    </div>
                    <div class="file-size">
                        ${formatSizeBadge(file.size_mb)}
                    </div>
                </div>
            `).join('');
            body.dataset.loaded = 'true';
            group.classList.add('expanded');
        } else {
            body.innerHTML = '<div class="text-center p-3 text-muted"><small>No files found</small></div>';
        }
    } catch (error) {
        console.error('Error loading files:', error);
        body.innerHTML = '<div class="text-center p-3 text-danger"><small>Error loading files</small></div>';
    }
}

// Load filtered files by extension and directory
async function loadFilteredFiles(extension, directory = null) {
    try {
        const container = document.getElementById('file-list-container');
        container.innerHTML = `
            <div class="loading">
                <div class="spinner-border text-primary" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <p class="mt-3">Loading files...</p>
            </div>
        `;

        // Get extension data
        const extData = extensionsData.find(e => e.extension === extension);
        
        if (!extData) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="bi bi-inbox"></i>
                    <p>No files found with extension ${extension}</p>
                </div>
            `;
            return;
        }

        let files = [];
        if (directory) {
            // Get files from specific directory
            const dirData = extData.directories.find(d => d.directory === directory);
            if (dirData) {
                files = dirData.files;
            }
        } else {
            // Get all files from all directories
            extData.directories.forEach(dir => {
                files = files.concat(dir.files);
            });
        }

        if (files.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <i class="bi bi-inbox"></i>
                    <p>No files found</p>
                </div>
            `;
            return;
        }

        document.getElementById('current-path').textContent = directory || `Filtered by extension: ${extension}`;
        document.getElementById('back-btn').style.display = 'none';

        let html = '<div class="file-list">';
        
        files.forEach(file => {
            html += `
                <div class="file-item">
                    <div class="file-icon file">
                        <i class="bi bi-file-earmark-text"></i>
                    </div>
                    <div class="file-info">
                        <div class="file-name">${file.name}</div>
                        <div class="file-meta">${file.path}</div>
                    </div>
                    <div class="file-size">
                        ${formatSizeBadge(file.size_mb)}
                    </div>
                </div>
            `;
        });

        html += '</div>';
        container.innerHTML = html;

    } catch (error) {
        console.error('Error loading filtered files:', error);
    }
}

// Reset filter
function resetFilter() {
    extensionFilter = null;
    currentExtension = null;
    showingDirectoryGroups = false;
    document.getElementById('filter-info').classList.remove('active');
    document.getElementById('reset-btn').style.display = 'none';
    document.getElementById('search-input').value = '';
    
    // Remove selection from table
    document.querySelectorAll('.extension-table tbody tr').forEach(row => {
        row.classList.remove('selected');
    });
    
    // Reset path history
    pathHistory = [];
    loadDirectory();
}

// Search functionality
function handleSearch() {
    const searchTerm = document.getElementById('search-input').value.toLowerCase();
    const container = document.getElementById('file-list-container');
    const allItems = container.querySelectorAll('.file-item, .directory-group');
    
    if (!searchTerm) {
        // Show all items
        allItems.forEach(item => item.style.display = '');
        return;
    }
    
    // Filter items based on search term
    allItems.forEach(item => {
        const text = item.textContent.toLowerCase();
        if (text.includes(searchTerm)) {
            item.style.display = '';
        } else {
            item.style.display = 'none';
        }
    });
}

// Search extensions
function handleExtensionSearch() {
    const searchTerm = document.getElementById('extension-search-input').value.toLowerCase();
    const rows = document.querySelectorAll('.extension-table tbody tr');
    
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        if (text.includes(searchTerm)) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
}

// Tab switching
function switchTab(tabName) {
    // Update tab buttons
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.tab === tabName) {
            btn.classList.add('active');
        }
    });
    
    // Show/hide tabs
    if (tabName === 'explorer') {
        document.getElementById('explorer-tab').style.display = 'block';
        document.getElementById('extensions-tab').style.display = 'none';
    } else if (tabName === 'extensions') {
        document.getElementById('explorer-tab').style.display = 'none';
        document.getElementById('extensions-tab').style.display = 'block';
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    // Initialize theme first
    initTheme();
    
    loadMetadata();
    loadDirectory();
    loadExtensions();

    document.getElementById('back-btn').addEventListener('click', goBack);
    document.getElementById('reset-btn').addEventListener('click', resetFilter);
    
    // Search listeners
    const searchInput = document.getElementById('search-input');
    searchInput.addEventListener('input', handleSearch);
    
    const extSearchInput = document.getElementById('extension-search-input');
    extSearchInput.addEventListener('input', handleExtensionSearch);
    
    // Tab button listeners
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.addEventListener('click', () => {
            switchTab(btn.dataset.tab);
        });
    });
});

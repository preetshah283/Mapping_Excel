function populateDropdown(selectElement, headers) {
    selectElement.innerHTML = '<option value="">Select a header</option><option value="Ignore">Ignore</option>';
    headers.forEach(header => {
        const option = document.createElement("option");
        option.value = header;
        option.text = header;
        selectElement.add(option);
    });
}

function addHeader() {
    const new_header = prompt('Enter a new header:');

    if (!new_header || new_header.trim() === "") {
        alert("Header name cannot be empty.");
        return;
    }

    fetch('/add_header', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: 'new_header=' + encodeURIComponent(new_header)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert(data.success);
            fetchAndPopulate();  // Refresh all dropdowns
        } else if (data.error) {
            alert(data.error);
        }
    })
    .catch(error => {
        console.error("Error:", error);
        alert("An error occurred while adding the header.");
    });
}

function fetchAndPopulate() {  // Function to fetch and populate
    
    const selects = document.querySelectorAll('select[name^="mapping_"]');
    const selectedValues = {};

    // Store current selections
    selects.forEach(select => {
        selectedValues[select.name] = select.value;
    });


    // Fetch and update dropdowns
    fetch('/get_all_headers')
        .then(response => response.json())
        .then(data => {
            if (data.headers) {
                selects.forEach(select => {
                    populateDropdown(select, data.headers);
                    // Reapply previous selections
                    if (selectedValues[select.name]) {
                        select.value = selectedValues[select.name];
                    }
                });
            } else if (data.error) {
                console.error(data.error);
                alert("Error fetching headers.");
            }
        })
        .catch(error => {
            console.error("Error:", error);
            alert("An error occurred while fetching headers.");
        });
}

// // Fetch headers on page load AND after adding a new header
// window.addEventListener('DOMContentLoaded', (event) => {
//     fetchAndPopulate();
// });

function validateDropdowns() {
    const dropdowns = document.querySelectorAll('select[id^="select_"]');
    for (const dropdown of dropdowns) {
        if (!dropdown.value) {
            alert(`Please select a value for "${dropdown.name.replace('mapping_', '')}"`);
            dropdown.focus(); // Focus on the first unselected dropdown
            return false; // Prevent form submission
        }
    }
    return true; // Allow form submission if all dropdowns are valid
}




window.addEventListener('DOMContentLoaded', (event) => {
    // fetch('/clear_headers', { method: 'POST' })
    //     .then(response => response.json())
    //     .then(data => {
    //         if (data.message) {
    //             console.log(data.message);
    //         }
    //     })
    //     .catch(error => {
    //         console.error("Error:", error);
    //     });

    fetchAndPopulate(); // Refresh dropdowns
});

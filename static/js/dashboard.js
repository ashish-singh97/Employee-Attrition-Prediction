// JavaScript for pagination
const commentsTable = document.getElementById('comments-table');
const sentimentTable = document.getElementById('sentiment-table');
const prevCommentsBtn = document.getElementById('prev-comments');
const nextCommentsBtn = document.getElementById('next-comments');
const prevSentimentBtn = document.getElementById('prev-sentiment');
const nextSentimentBtn = document.getElementById('next-sentiment');

let commentsPage = 1;
let sentimentPage = 1;
const rowsPerPage = 5;

function updateTableVisibility() {
    const commentRows = commentsTable.querySelectorAll('tbody tr');
    const sentimentRows = sentimentTable.querySelectorAll('tbody tr');

    commentRows.forEach((row, index) => {
        if (index < commentsPage * rowsPerPage && index >= (commentsPage - 1) * rowsPerPage) {
            row.style.display = 'table-row';
        } else {
            row.style.display = 'none';
        }
    });

    sentimentRows.forEach((row, index) => {
        if (index < sentimentPage * rowsPerPage && index >= (sentimentPage - 1) * rowsPerPage) {
            row.style.display = 'table-row';
        } else {
            row.style.display = 'none';
        }
    });
}

updateTableVisibility();

prevCommentsBtn.addEventListener('click', () => {
    if (commentsPage > 1) {
        commentsPage--;
        updateTableVisibility();
    }
});

nextCommentsBtn.addEventListener('click', () => {
    const totalCommentRows = commentsTable.querySelectorAll('tbody tr').length;
    if (commentsPage * rowsPerPage < totalCommentRows) {
        commentsPage++;
        updateTableVisibility();
    }
});

prevSentimentBtn.addEventListener('click', () => {
    if (sentimentPage > 1) {
        sentimentPage--;
        updateTableVisibility();
    }
});

nextSentimentBtn.addEventListener('click', () => {
    const totalSentimentRows = sentimentTable.querySelectorAll('tbody tr').length;
    if (sentimentPage * rowsPerPage < totalSentimentRows) {
        sentimentPage++;
        updateTableVisibility();
    }
});


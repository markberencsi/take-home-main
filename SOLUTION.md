<h2>Short version of the problem description:</h2>
When a proposal is accepted there is no "reason" field in the response, and the PATCH method explicitly looks for that value in the stored proposal when checking for duplicate requests, and disregards what the proposal response value was, so it is possible to record a reason even after clicking on accept beforehand.

<h2>My general approach to this task:</h2>
I aimed to preserve every functionality and layout as it was and tried to focus only on the instructions written in the readme file

<h2>How I approached the problem:</h2>
<ol>
    <li>Reproduced the inconsistent state using the UI so i can grasp what is going on on a high level.</li>
    <li>Checked what requests and responses are happening under the hood while going through the process.</li>
    <li>Noticed that POST request is sent to the server when a link is clicked, then a PATCH updates the proposal after the form is submitted.</li>
    <li>Looked at the part of the code that is responsible for handling those requests.</li>
    <li>Recognised how the PATCH handler only looks at the "reason" field which is not present in a positive response hence the inconsistent state after accepting a proposal (which contains no reason) and then sending a reject response (which does contain) as well.</li>
    <li>Noticed the 4xx status codes being generic 400 instead of more accurate ones</li>
    <li>Looked at the part of the code that is responsible for dispatching those requests on the frontend.</li>
    <li>Recognised that the review form does not care about the actual proposal response value, only what is given to it by the page url.</li>
    <li>Looked at  the tests to see how this wasnt caught, and found that in the PATCH testing we only check that the reject outcome of the flow can not be done twice, but does not test for when a user abandons the accept side of the flow and tries again with a decline. I also noticed how in the reject test the match_rating field is present and tested even though the UI is missing this element.</li>
</ol>

<h2>Based on these findings here are the takeaways:</h2>
<ul>
    <li>The criteria for rejecting a second response needs to be adjusted.</li>
    <li>The criteria for accepting a "reason" should be adjusted to be only viable when the response value is reject.</li>
    <li>The UI needs to be extended with the missing match_rating on the reject side.</li>
    <li>The tests need to be extended so we dont end up in this position again.</li>
</ul>

<h2>Considering the time constraints I did not implement the following:</h2>

<h3>What I would change:</h3> 
<ul>
    <li>proposal.response field, not descriptive enough, causes confusion in the code. A name like mentor_response would solve this.</li>
    <li>the solution for when the mentor user abandons the accept/reject flow could be more sophisticated.</li>
</ul>

<h3>What I would add:</h3> 
<ul>
    <li>implement the actual security.(Currently i can GET the proposals, pick a UUID then use it to assemble my own request)</li>
    <li>implement proper status change for the is_closed_for_proposals(self) method in the mentor_request (currently nothing changes that status) so we dont need the kinda convoluted solutions in the ReviewStudent.jsx that i have now</li>
    <li>translation for the strings in the frontend</li>
    <li>A bit more pondering time for the status codes to make sure they are completely correct</li>
</ul>

<h4>AI Use disclaimer:</h4>
I did not use AI for this project because the task was so well described and the codebase was sufficient enough for an agent to understand in my opinion, so a well written prompt could have solved the whole task probably, which would result in close to 0 of my skills displayed. I considered using it to do a last pass on the codebase to catch some oversights/small errors but I abandoned the idea because it would have taken more time to set up and document the usage than it took me to write this disclaimer.
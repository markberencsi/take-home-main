import { useEffect, useState } from "react";
import { useLocation, useParams } from "react-router-dom";

import * as api from "../api";
import { FeedbackForm } from "./MatchingFeedbackForm";

export function ReviewStudent() {
  const { uuid } = useParams();
  const { pathname } = useLocation();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(false);
  const [responseRecorded, setResponseRecorded] = useState(false);
  const [isMatched, setIsMatched] = useState(false);
  const [hasReason, setHasReason] = useState(false);
  const [hasMatchingRate, setHasMatchingRate] = useState(false);
  const [studentName, setStudentName] = useState("The student");
  const [response, setResponse] = useState("n/a")
  
  const visitedResponseLinkValue = pathname.includes("accept") ? "accept" : "reject";

  useEffect(() => {
    setLoading(true);
    Promise.all([
      api.getProposalActive(uuid).then(({ data }) => {
        setIsMatched(data.is_matched);
        setStudentName(data.student_name);
        setHasMatchingRate(data.has_rating);
        setHasReason(data.has_reason);
        if(data.response_value === null){
          setResponse(visitedResponseLinkValue)
          api.updateReviewStudent(uuid, { response : visitedResponseLinkValue })
        }
        else{
          setResponse(data.response_value)
        }
      }),
      
    ])
      .then(() => {
        setResponseRecorded(true);
      })
      .catch((err) => {
        if (err.response && err.response.data?.error === "Response already recorded") {
          setResponseRecorded(true);
        } else {
          setError(true);
        }
      })
      .finally(() => {
        setLoading(false);
      });
    }, [visitedResponseLinkValue]);
    
    return (
      <div className="panel">
      {loading && <p>Loading…</p>}
      {error && (
        <div className="alert alert-danger">
          Something went wrong. Please contact us at mentors@example.com.
        </div>
      )}
      {/* The accept link way: */}
      {responseRecorded && response === "accept" && response === visitedResponseLinkValue && !hasMatchingRate && (
        <div className="alert alert-success">Your response has been recorded.</div>
      )}
      {responseRecorded && response === "accept" && response === visitedResponseLinkValue && hasMatchingRate &&(
        <div className="alert alert-warning">
          Thank you for your interest! {studentName} is no longer looking for a mentor, so we will
          be on the lookout for another stellar student for you!
        </div>
      )}
      {responseRecorded && response === "reject" && response != visitedResponseLinkValue && !hasMatchingRate &&(
        <>
          <div className="alert alert-warning">You've already rejected this proposal finish the process!</div>
          <FeedbackForm uuid={uuid} response={response} updateResponse={api.partialUpdateReviewStudent} />
        </>
      )}
      {responseRecorded && response === "reject" && response != visitedResponseLinkValue && hasMatchingRate && hasReason &&(
        <>
          <div className="alert alert-warning">You've already rejected this proposal!</div>
        </>
      )}
      {/* The reject link way: */}
      {responseRecorded && response === "reject" && response === visitedResponseLinkValue && hasReason && hasMatchingRate &&(
        <div className="alert alert-warning">
          Thank you for your interest! You've already rejected the offer of {studentName}, so we will
          be on the lookout for another stellar student for you!
        </div>
      )}
      {responseRecorded && response === "accept" && response != visitedResponseLinkValue && !hasMatchingRate &&(
        <>
          <div className="alert alert-warning">You've already accepted this proposal finish the process!</div>
          <FeedbackForm uuid={uuid} response={response} updateResponse={api.partialUpdateReviewStudent} />
        </>
      )}
      {responseRecorded && response === "accept" && response != visitedResponseLinkValue && hasMatchingRate &&(
        <div className="alert alert-warning">You've already accepted this proposal!</div>
      )}
      {/* The initial click: */}
      {responseRecorded && response === visitedResponseLinkValue && !hasMatchingRate && !hasReason &&(
        <FeedbackForm uuid={uuid} response={response} updateResponse={api.partialUpdateReviewStudent} />
      )}
    </div>
  );
}

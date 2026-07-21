from fastapi import APIRouter, HTTPException
from langchain_core.documents import Document
from services.vector_service import text_splitter,vector_db

from services.youtubeTranscript import get_youtube_transcript,extract_video_id
from schemas.youtube import (
    TranscriptRequest,
    TranscriptResponse,
)

router = APIRouter(
    prefix="/youtube",
    tags=["YouTube"],
)


@router.post(
    "/transcript",
    response_model=TranscriptResponse,
)
async def get_transcript(request: TranscriptRequest):

    try:
        video_id =extract_video_id(
            request.url
        )

        transcript = get_youtube_transcript(
            video_id
        )
        
        document = Document(
            page_content=transcript,
            metadata={
                "source": "transcript",
                "video_id": video_id,
                "type": "youtube_transcript"
            }
        )
        chunks = text_splitter.split_documents([document])
        print(chunks)
        
        ids= vector_db.add_documents(chunks)

        
        return TranscriptResponse(
            video_id=video_id,
            message="youtube_transcript succesfully store",
            documnet_store=len(ids)
        )

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )